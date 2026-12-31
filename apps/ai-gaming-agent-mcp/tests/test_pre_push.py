"""Exercise the pre-push hook with real Git objects and a tiny stand-in gate."""

import os
import subprocess
from pathlib import Path

import pytest

HOOK = Path(__file__).resolve().parents[3] / ".githooks/pre-push"


@pytest.fixture
def push_repo(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Path, str, str]:
    repo = tmp_path / "source checkout"
    repo.mkdir()
    scratch = tmp_path / "temporary checkouts"
    scratch.mkdir()
    monkeypatch.setenv("TMPDIR", str(scratch))

    def git(*args: str) -> str:
        return subprocess.check_output(
            ["git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false", *args],
            cwd=repo,
            text=True,
        ).strip()

    git("init", "-q")
    git("config", "user.name", "Hook test")
    git("config", "user.email", "hook-test@example.invalid")

    hook = repo / ".githooks/pre-push"
    hook.parent.mkdir()
    hook.write_bytes(HOOK.read_bytes())
    check = repo / "bin/check"
    check.parent.mkdir()
    check.write_text(
        "#!/bin/sh\nset -eu\ngit rev-parse HEAD\n"
        'test ! -e untracked\ntest -z "$(git status --porcelain)"\n'
        'test -z "${UV_PROJECT_ENVIRONMENT:-}${VIRTUAL_ENV:-}"\n'
        'if read -r line; then exit 2; fi\nread -r status < result\nexit "$status"\n'
    )
    check.chmod(0o755)
    (repo / "result").write_text("0\n")
    git("add", ".")
    git("commit", "-qm", "Passing gate")
    good = git("rev-parse", "HEAD")

    (repo / "result").write_text("75\n")
    git("commit", "-qam", "Gate cannot run")
    bad = git("rev-parse", "HEAD")
    return repo, good, bad


def ref_line(oid: str, name: str) -> str:
    return f"refs/heads/{name} {oid} refs/heads/{name} {'0' * len(oid)}\n"


def invoke(repo: Path, *updates: str) -> subprocess.CompletedProcess[str]:
    result = subprocess.run(
        ["bash", ".githooks/pre-push", "origin", "unused"],
        cwd=repo,
        input="".join(updates),
        capture_output=True,
        text=True,
        env={
            **os.environ,
            "GIT_DIR": str(repo / ".git"),
            "GIT_INDEX_FILE": str(repo / ".git/index"),
            "UV_PROJECT_ENVIRONMENT": str(repo / ".venv"),
            "VIRTUAL_ENV": str(repo / ".venv"),
        },
    )
    assert not list(Path(os.environ["TMPDIR"]).iterdir()), "Temporary checkouts were not cleaned up"
    return result


def test_checks_outgoing_commit_without_dirty_checkout(push_repo: tuple[Path, str, str]) -> None:
    repo, good, bad = push_repo
    (repo / "result").write_text("1\n")
    (repo / "untracked").touch()

    result = invoke(repo, ref_line(good, "passing"))

    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == [good]
    assert (repo / "result").read_text() == "1\n"
    assert (repo / "untracked").exists()
    assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip() == bad


def test_checks_later_updates_and_preserves_gate_exit_status(push_repo: tuple[Path, str, str]) -> None:
    repo, good, bad = push_repo
    (repo / "result").write_text("0\n")

    result = invoke(repo, ref_line(good, "passing"), ref_line(bad, "unreachable"))

    assert result.returncode == 75, result.stderr
    assert result.stdout.splitlines() == [good, bad]


def test_skips_deletions_and_no_updates(push_repo: tuple[Path, str, str]) -> None:
    repo, good, _ = push_repo
    deletion = f"(delete) {'0' * len(good)} refs/heads/old {good}\n"

    for updates in ((), (deletion,)):
        result = invoke(repo, *updates)
        assert result.returncode == 0, result.stderr
        assert not result.stdout
