"""MCP Tools for AI Gaming Agent.

Tools are organized into modules:
- screen: screenshot, get_screen_size
- mouse: click, double_click, move_to, drag_to, scroll, get_mouse_position
- keyboard: type_text, press_key, hotkey
- files: read_file, write_file, list_files, upload_file, download_file
- system: execute_command, get_system_info, list_windows, focus_window
- workflow: run_workflow, demo_terminal_workflow (composite tools for multi-step automation)
- vlm: analyze_screen (vision language model analysis)

Import tools directly from submodules to avoid GUI dependency issues:
    from ai_gaming_agent.tools.files import read_file
"""

import importlib
import os
import sys
from types import ModuleType

__all__ = [
    # Screen
    "screenshot",
    "get_screen_size",
    # Mouse
    "click",
    "double_click",
    "move_to",
    "drag_to",
    "scroll",
    "get_mouse_position",
    # Keyboard
    "type_text",
    "press_key",
    "hotkey",
    # Files
    "read_file",
    "write_file",
    "list_files",
    "upload_file",
    "download_file",
    # System
    "execute_command",
    "get_system_info",
    "list_windows",
    "focus_window",
    # Workflow
    "run_workflow",
    "demo_terminal_workflow",
    # VLM
    "analyze_screen",
]

_MODULE_MAP = {
    "screenshot": "screen",
    "get_screen_size": "screen",
    "click": "mouse",
    "double_click": "mouse",
    "move_to": "mouse",
    "drag_to": "mouse",
    "scroll": "mouse",
    "get_mouse_position": "mouse",
    "type_text": "keyboard",
    "press_key": "keyboard",
    "hotkey": "keyboard",
    "read_file": "files",
    "write_file": "files",
    "list_files": "files",
    "upload_file": "files",
    "download_file": "files",
    "execute_command": "system",
    "get_system_info": "system",
    "list_windows": "system",
    "focus_window": "system",
    # Workflow
    "run_workflow": "workflow",
    "demo_terminal_workflow": "workflow",
    # VLM
    "analyze_screen": "vlm",
}


def _declare_x11_session() -> None:
    """Say the session is X11 when it is and nobody did.

    pyscreeze picks its screenshot tool from XDG_SESSION_TYPE when it is imported. A virtual display
    (bin/dev), a service or an ssh login does not set it to "x11", and then pyscreeze ignores scrot and
    every screenshot fails.
    """
    env = os.environ
    x11_only = sys.platform.startswith("linux") and env.get("DISPLAY") and not env.get("WAYLAND_DISPLAY")
    if x11_only and env.get("XDG_SESSION_TYPE") != "wayland":
        env["XDG_SESSION_TYPE"] = "x11"


def _load_pyautogui() -> ModuleType:
    """Load lazily, containing dependency exits only at the import boundary."""
    tk_guidance = (
        "Ensure tkinter is available for the Python interpreter running the agent; "
        "on Debian/Ubuntu, install python3-tk (sudo apt install python3-tk). "
        "This addresses missing Tk support, not other display or dependency errors."
    )
    _declare_x11_session()
    try:
        import pyautogui
    except SystemExit as exc:
        raise RuntimeError(
            f"PyAutoGUI initialization exited (SystemExit: {exc.code!r}). "
            f"A dependency may be missing tkinter. {tk_guidance}"
        ) from exc
    except ImportError as exc:
        if exc.name not in {"tkinter", "_tkinter"}:
            raise
        raise RuntimeError(f"PyAutoGUI initialization failed: {exc}. {tk_guidance}") from exc
    return pyautogui


def __getattr__(name: str):
    """Lazy import to avoid loading GUI dependencies unnecessarily."""
    if name in _MODULE_MAP:
        module = importlib.import_module(f".{_MODULE_MAP[name]}", __name__)
        return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
