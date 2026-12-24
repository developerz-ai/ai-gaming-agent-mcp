# Testing Guide

This document explains the testing strategy for AI Gaming Agent.

## Test Categories

### Unit Tests (CI)

**Location:** `apps/ai-gaming-agent-mcp/tests/` (excluding `apps/ai-gaming-agent-mcp/tests/integration/`)

Unit tests verify individual components without requiring a display:
- Configuration loading/saving
- File operations
- Tool interfaces

**Run locally:**
```bash
(cd apps/ai-gaming-agent-mcp && uv run pytest tests/ --ignore=tests/integration -v)
```

**Runs in CI:** Yes (GitHub Actions)

### Integration Tests

**Location:** `apps/ai-gaming-agent-mcp/tests/integration/`

Integration tests perform **real GUI automation**:
- Actual mouse movements and clicks
- Real keyboard input
- Terminal/application launching
- OCR screen verification

**Runs in CI:** Yes, in the `gui` job, on a virtual display (Xvfb) with a window manager (openbox) and xterm. There a test that would skip fails instead, so the suite cannot go silent.

**Run locally** (this moves your mouse and types into the focused window):
```bash
(cd apps/ai-gaming-agent-mcp && uv run pytest tests/integration -v)
```

## Integration Test Requirements

### System Dependencies

**Linux:**
```bash
sudo apt install tesseract-ocr python3-tk scrot
```

**macOS:**
```bash
brew install tesseract
```

**Windows:**
- Download tesseract from: https://github.com/UB-Mannheim/tesseract/wiki
- Add to PATH

### Python Dependencies

```bash
(cd apps/ai-gaming-agent-mcp && uv sync --extra integration)
```

This installs:
- `pytest` - Test framework
- `pytesseract` - Python wrapper for tesseract OCR
- `httpx>=0.27.0` - HTTP client used by the full workflow tests

## Integration Test Details

### Screen Capture Tests

| Test | What it does |
|------|--------------|
| `test_screenshot_returns_image` | Takes real screenshot, verifies base64 PNG |
| `test_get_screen_size` | Gets actual display resolution |
| `test_ocr_screen_content` | Takes screenshot, runs OCR, finds text |

### Mouse Control Tests

| Test | What it does |
|------|--------------|
| `test_mouse_position` | Gets current cursor coordinates |
| `test_mouse_move` | Moves cursor to (100, 100), verifies position |
| `test_mouse_click` | Clicks in screen center |

### Keyboard Control Tests

| Test | What it does |
|------|--------------|
| `test_type_text` | Types "test" string |
| `test_press_key` | Presses Escape key |
| `test_hotkey` | Presses Ctrl+A |

### Terminal Workflow Tests

| Test | What it does |
|------|--------------|
| `test_terminal_workflow` | Opens terminal, types command, takes screenshot, closes |
| `test_terminal_with_ocr_verification` | Full E2E: open terminal, type echo, verify output via OCR, close |

### Batch Operations Test

`test_batch_gui_operations` runs these in sequence:
1. Get screen size
2. Take screenshot
3. Move mouse to center
4. Click
5. Type text
6. Press Escape
7. Take final screenshot

## Platform Support

### Linux
- Terminals: gnome-terminal, konsole, xterm, xfce4-terminal
- Display: X11 or Wayland (XWayland)
- Close: Alt+F4

### Windows
- Terminal: cmd
- Close: Alt+F4

### macOS
- Terminal: Terminal.app
- Close: Cmd+Q

## CI/CD Configuration

### GitHub Actions Workflow

CI is defined in `.github/workflows/ci.yml`, which is the single source of
truth for what CI runs (pushes and pull requests targeting `main`). This
section is a pointer, not a second copy of the workflow — the same pattern as
`bin/check-docs-note.txt` — and if it ever disagrees with the workflow file,
the workflow file wins.

### Key Points

1. **Least privilege**: the workflow declares `permissions: contents: read` at the top level — the `test` job itself sets no permissions key — so CI can read the repository, never write.
2. **Pinned actions**: both `actions/checkout` and `astral-sh/setup-uv` are pinned to a full commit SHA with the release tag kept in a trailing comment, so updates are deliberate SHA bumps rather than floating version tags.
3. **Nothing skips in CI**: GitHub sets `CI=true`; the integration tests read it and fail where they would skip on a machine without a display, a terminal or tesseract.
4. **Single Python version**: 3.12, installed with `uv python install`.
5. **Package manager**: uv (fast, deterministic).
6. **Linting**: ruff (fast, comprehensive).
7. **Named steps run from `apps/ai-gaming-agent-mcp`**: the three uv commands — `uv sync --extra dev`, `uv run ruff check src tests`, and `uv run pytest tests/ --ignore=tests/integration -v` — each set `working-directory: apps/ai-gaming-agent-mcp`.
8. **Linux GUI prerequisites**: `xvfb`, `scrot`, `python3-tk`, and `python3-dev` are installed by a separate step that runs at the repository root — it sets no `working-directory`.
9. **Integration tests run in their own `gui` job**: Xvfb, openbox, xterm, xclip, scrot and tesseract, with `tests/integration/Xresources` giving xterm an OCR-sized font and Ctrl+V as paste.

## Writing New Tests

### Unit Tests

Place in `apps/ai-gaming-agent-mcp/tests/test_*.py`:
```python
def test_my_feature():
    from ai_gaming_agent.tools.files import read_file
    result = read_file("/tmp/test.txt")
    assert result["success"] is True
```

### Integration Tests

Place in `apps/ai-gaming-agent-mcp/tests/integration/test_*.py`:
```python
import pytest

pytestmark = pytest.mark.integration

class TestMyFeature:
    def test_gui_action(self, ensure_gui):
        from ai_gaming_agent.tools.mouse import click
        result = click(100, 100)
        assert result["success"] is True
```

Use the `ensure_gui` fixture to verify pyautogui is available.

## Debugging Integration Tests

### Run single test with output:
```bash
(cd apps/ai-gaming-agent-mcp && uv run pytest tests/integration/test_gui_automation.py::TestTerminalAutomation::test_terminal_workflow -v -s)
```

### Check why tests are skipped:
```bash
(cd apps/ai-gaming-agent-mcp && uv run pytest tests/integration -v --collect-only)
```

### Run with warnings:
```bash
(cd apps/ai-gaming-agent-mcp && uv run pytest tests/integration -v -W default)
```
