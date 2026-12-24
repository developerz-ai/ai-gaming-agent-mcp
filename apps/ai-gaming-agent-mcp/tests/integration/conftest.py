"""Pytest configuration for integration tests."""

import os
import sys

import pytest

IN_CI = bool(os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS"))


def pytest_configure(config):
    """Register the integration marker."""
    config.addinivalue_line("markers", "integration: marks tests as integration tests (require display)")


def _missing_gui() -> str | None:
    """Why the GUI tests cannot run here, or None when they can."""
    if sys.platform == "linux" and not os.environ.get("DISPLAY"):
        return "No DISPLAY environment variable"
    try:
        from ai_gaming_agent.tools import _load_pyautogui

        _load_pyautogui()
    except Exception as e:
        return f"pyautogui not available: {e}"
    return None


def pytest_collection_modifyitems(config, items):
    """Skip the integration tests where there is no GUI; in CI that is a broken job, so fail."""
    reason = _missing_gui()
    if reason is None:
        return
    if IN_CI:
        pytest.exit(f"integration tests cannot run in this CI job: {reason}", returncode=1)
    for item in items:
        if "integration" in str(item.fspath):
            item.add_marker(pytest.mark.skip(reason=reason))


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """In CI a test that skips itself (no terminal, no tesseract) fails: the job must provide both."""
    report = yield
    if IN_CI and report.skipped:
        report.outcome = "failed"
        report.longrepr = f"skipped in CI: {call.excinfo.value if call.excinfo else report.longrepr}"
    return report
