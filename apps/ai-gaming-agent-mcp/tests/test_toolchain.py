"""Hermetic subprocess contracts for runnable uv discovery in setup/check."""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
SYNC = "sync --extra dev"
GUI_SYNC = "sync --extra dev --extra integration"
GRADING = [
    "run --no-sync ruff check src tests",
    "run --no-sync pytest tests/ --ignore=tests/integration -v",
    "run --no-sync pytest tests/integration -v",
]
FALLBACKS = [".local/share/mise/shims", ".local/bin", ".cargo/bin"]


class Sandbox:
    def __init__(self, root: Path, script: str) -> None:
        self.root = root
        self.script = script
        self.home = root / "home"
        self.tools = root / "tools"
        self.system = root / "system-bin"
        self.app = root / "apps/ai-gaming-agent-mcp"
        self.log = root / "calls.log"
        for directory in (self.home, self.tools, self.system, self.app, root / "bin"):
            directory.mkdir(parents=True)
        for tool in ("bash", "dirname"):
            executable = shutil.which(tool)
            assert executable is not None, f"test requires {tool}"
            (self.tools / tool).symlink_to(executable)
        source = (REPO_ROOT / "bin" / script).read_text()
        # [bot] Redirect only the fixed system fallback; never run the host's uv.
        assert '"/usr/local/bin"' in source
        self.launcher = root / "bin" / script
        self.launcher.write_text(source.replace('"/usr/local/bin"', '"$TEST_SYSTEM_BIN"'))
        self.launcher.chmod(0o755)
        self.executable(
            self.tools / "mise",
            'printf "mise %s\\n" "$*" >> "$TEST_LOG"\nexit 1\n',
        )
        if script == "check":
            for tool in ("env", "mktemp", "rm", "sh", "sleep", "timeout", "touch"):
                executable = shutil.which(tool)
                assert executable is not None, f"test requires {tool}"
                (self.tools / tool).symlink_to(executable)
            for tool in ("Xvfb", "xauth", "xterm", "xclip", "scrot", "tesseract"):
                self.executable(self.tools / tool, "exit 99\n")
            self.executable(self.tools / "fc-match", "printf 'DejaVu Sans Mono'\n")
            self.executable(self.tools / "openbox", 'sh -c "$2" || exit 1\nexec sleep 30\n')
            self.executable(self.tools / "xvfb-run", 'shift 3\nexec "$@"\n')

    @staticmethod
    def executable(path: Path, body: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("#!/usr/bin/env bash\n" + body)
        path.chmod(0o755)

    def uv(self, directory: Path, name: str, *, broken: bool = False) -> Path:
        body = f'printf "{name}|%s|%s\\n" "$*" "$PWD" >> "$TEST_LOG"\n'
        if broken:
            body += 'echo "mise: uv version is not installed" >&2\nexit 127\n'
        else:
            body += """case "$*" in
  --version) printf 'uv 0.test\n' ;;
  'sync --extra dev'|'sync --extra dev --extra integration') echo 'sync output'; exit "${SYNC_EXIT:-0}" ;;
  'run --no-sync ruff check src tests') echo 'ruff output'; exit "${RUFF_EXIT:-0}" ;;
  'run --no-sync pytest tests/ --ignore=tests/integration -v') echo 'pytest output'; exit "${PYTEST_EXIT:-0}" ;;
  'run --no-sync pytest tests/integration -v') echo 'gui output'; exit "${GUI_EXIT:-0}" ;;
  *) exit 99 ;;
esac
"""
        self.executable(directory / "uv", body)
        return directory

    def run(self, *paths: Path, **controls: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(self.launcher)],
            cwd=self.root,
            env={
                "HOME": str(self.home),
                "PATH": os.pathsep.join(str(path) for path in (*paths, self.tools)),
                "TEST_LOG": str(self.log),
                "TEST_SYSTEM_BIN": str(self.system),
                **controls,
            },
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )

    def calls(self, name: str) -> list[str]:
        lines = self.log.read_text().splitlines() if self.log.exists() else []
        assert not any(line.startswith("mise ") for line in lines), "discovery must not install toolchains"
        calls = []
        for line in lines:
            executable, args, cwd = line.split("|")
            if executable == name:
                if args != "--version":
                    assert cwd == str(self.app)
                calls.append(args)
        return calls

    def expected(self) -> list[str]:
        if self.script == "check":
            return ["--version", SYNC, *GRADING[:2], GUI_SYNC, GRADING[2]]
        return ["--version", SYNC]


@pytest.fixture(params=["setup", "check"])
def sandbox(tmp_path: Path, request: pytest.FixtureRequest) -> Sandbox:
    return Sandbox(tmp_path, request.param)


def test_toolchain_working_path_uv_wins(sandbox: Sandbox) -> None:
    first = sandbox.uv(sandbox.root / "first bin", "first")
    second = sandbox.uv(sandbox.root / "second", "second")
    sandbox.uv(sandbox.home / FALLBACKS[0], "home")
    result = sandbox.run(first, second)
    assert result.returncode == 0, result.stderr
    assert sandbox.calls("first") == sandbox.expected()
    assert sandbox.calls("second") == []
    assert sandbox.calls("home") == []


def test_toolchain_skips_broken_path_shim(sandbox: Sandbox) -> None:
    shim = sandbox.uv(sandbox.root / "mise-shims", "broken", broken=True)
    working = sandbox.uv(sandbox.root / "working bin", "working")
    sandbox.uv(sandbox.home / FALLBACKS[0], "home")
    result = sandbox.run(shim, working)
    assert result.returncode == 0, result.stderr
    assert sandbox.calls("broken") == ["--version"]
    assert sandbox.calls("working") == sandbox.expected()
    assert sandbox.calls("home") == []


@pytest.mark.parametrize("fallback", [*FALLBACKS, "system"])
def test_toolchain_uses_existing_fallback(sandbox: Sandbox, fallback: str) -> None:
    shim = sandbox.uv(sandbox.root / "mise-shims", "broken", broken=True)
    for directory in FALLBACKS:
        sandbox.uv(sandbox.home / directory, "broken-home", broken=True)
    target = sandbox.system if fallback == "system" else sandbox.home / fallback
    sandbox.uv(target, "fallback")
    result = sandbox.run(shim)
    assert result.returncode == 0, result.stderr
    assert sandbox.calls("broken") == ["--version"]
    assert all(call == "--version" for call in sandbox.calls("broken-home"))
    assert sandbox.calls("fallback") == sandbox.expected()


@pytest.mark.parametrize("broken", [False, True])
def test_toolchain_unavailable_refuses_to_grade(sandbox: Sandbox, broken: bool) -> None:
    if broken:
        sandbox.uv(sandbox.tools, "broken", broken=True)
        for directory in FALLBACKS:
            sandbox.uv(sandbox.home / directory, "broken", broken=True)
        sandbox.uv(sandbox.system, "broken", broken=True)
    result = sandbox.run()
    assert result.returncode == 75, result.stderr
    assert "uv" in result.stderr
    assert "https://docs.astral.sh/uv/" in result.stderr
    assert all(call == "--version" for call in sandbox.calls("broken"))
    assert "linting" not in result.stdout
    assert "unit tests" not in result.stdout


def test_toolchain_failed_sync_never_retries_or_grades(sandbox: Sandbox) -> None:
    shim = sandbox.uv(sandbox.root / "mise-shims", "broken", broken=True)
    working = sandbox.uv(sandbox.root / "working", "working")
    sandbox.uv(sandbox.home / FALLBACKS[0], "alternate")
    result = sandbox.run(shim, working, SYNC_EXIT="23")
    assert result.returncode == 75, result.stderr
    assert "sync output" in result.stdout
    assert f"uv {SYNC} failed" in result.stderr
    assert sandbox.calls("working") == ["--version", SYNC]
    assert sandbox.calls("alternate") == []
    assert sandbox.calls("broken") == ["--version"]


@pytest.mark.parametrize(
    ("stage", "diagnostic", "grading_count"),
    [("RUFF", "ruff reported lint errors", 1), ("PYTEST", "unit test suite failed", 2), ("GUI", "GUI/OCR test suite failed", 3)],
)
def test_toolchain_grading_failure_stays_red(tmp_path: Path, stage: str, diagnostic: str, grading_count: int) -> None:
    sandbox = Sandbox(tmp_path, "check")
    shim = sandbox.uv(sandbox.root / "mise-shims", "broken", broken=True)
    working = sandbox.uv(sandbox.root / "working", "working")
    sandbox.uv(sandbox.home / FALLBACKS[0], "alternate")
    result = sandbox.run(shim, working, **{f"{stage}_EXIT": "2"})
    assert result.returncode == 1, result.stderr
    assert f"{stage.lower()} output" in result.stdout
    assert diagnostic in result.stderr
    expected = sandbox.expected() if stage == "GUI" else ["--version", SYNC, *GRADING[:grading_count]]
    assert sandbox.calls("working") == expected
    assert sandbox.calls("alternate") == []
    assert sandbox.calls("broken") == ["--version"]


def _installer_tools(sandbox: Sandbox, *, pinned: bool) -> None:
    """Fake the download, not the check: `curl` hands over an installer, `sha256sum` is the real one."""
    for tool in ("cat", "chmod", "mkdir", "mktemp", "rm", "sh", "sha256sum"):
        executable = shutil.which(tool)
        assert executable is not None, f"test requires {tool}"
        (sandbox.tools / tool).symlink_to(executable)
    working = sandbox.uv(sandbox.root / "release", "installed") / "uv"
    installer = sandbox.root / "installer.sh"
    installer.write_text(
        f'mkdir -p "$UV_INSTALL_DIR"\ncat "{working}" > "$UV_INSTALL_DIR/uv"\nchmod +x "$UV_INSTALL_DIR/uv"\n'
    )
    # The script pins the real installer's digest; here it pins the fake one's. CI's `gui` job runs
    # setup against the real download, so a wrong digest in bin/setup is red there.
    source = sandbox.launcher.read_text()
    digest = hashlib.sha256(installer.read_bytes()).hexdigest()
    patched, count = re.subn(r"(?m)^UV_INSTALLER_SHA256=[0-9a-f]{64}$", f"UV_INSTALLER_SHA256={digest}", source)
    assert count == 1, "bin/setup pins exactly one installer digest"
    sandbox.launcher.write_text(patched)
    if not pinned:
        installer.write_text(installer.read_text() + "# one byte more\n")
    sandbox.executable(
        sandbox.tools / "curl",
        'printf "curl|%s|\\n" "${@: -1}" >> "$TEST_LOG"\n'
        'while [ "$1" != "-o" ]; do shift; done\n'
        f'cat "{installer}" > "$2"\n',
    )


def test_setup_installs_the_pinned_uv_when_only_a_dead_shim_exists(tmp_path: Path) -> None:
    sandbox = Sandbox(tmp_path, "setup")
    shim = sandbox.uv(sandbox.home / FALLBACKS[0], "broken", broken=True)
    _installer_tools(sandbox, pinned=True)
    result = sandbox.run(shim)
    assert result.returncode == 0, result.stderr
    assert sandbox.calls("installed") == ["--version", SYNC]
    assert (sandbox.home / ".local/bin/uv").exists()
    assert "https://astral.sh/uv/0.13.15/install.sh" in sandbox.log.read_text()
    assert "mise " not in sandbox.log.read_text()


def test_setup_never_runs_an_installer_that_is_not_the_pinned_one(tmp_path: Path) -> None:
    sandbox = Sandbox(tmp_path, "setup")
    _installer_tools(sandbox, pinned=False)
    result = sandbox.run()
    assert result.returncode == 75, result.stderr
    assert "is not the pinned one" in result.stderr
    assert sandbox.calls("installed") == []
    assert not (sandbox.home / ".local/bin/uv").exists()
