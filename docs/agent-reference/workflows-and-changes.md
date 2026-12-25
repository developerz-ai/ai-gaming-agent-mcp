# Workflow tools and making changes

Moved out of the root `CLAUDE.md`, which says when to read it.

## Workflow Automation

The platform includes two new workflow tools for executing sequences of actions:

### `demo_terminal_workflow(text: str)`
A ready-made workflow that:
1. Detects platform and terminal
2. Opens a new terminal window
3. Types the provided text (uses fast paste input by default for speed)
4. Presses Enter to execute
5. Captures screenshot
6. Closes the terminal

**Perfect for:** Testing, demos, and simple terminal commands.

**Example:**
```json
{
  "tool": "demo_terminal_workflow",
  "args": { "text": "echo hello world" }
}
```

### `run_workflow(steps: list[dict])`
A generic workflow executor that chains multiple actions:
1. Accepts array of steps
2. Executes each step sequentially
3. Supports delays between steps (`wait_ms`)
4. Returns success/failure for each step
5. Optional error handling strategies

**Perfect for:** Complex automation sequences, batch operations.

**Example with character-by-character typing:**
```json
{
  "tool": "run_workflow",
  "args": {
    "steps": [
      {
        "tool": "execute_command",
        "args": { "command": "gnome-terminal" },
        "wait_ms": 1500
      },
      {
        "tool": "type_text",
        "args": { "text": "python script.py" },
        "wait_ms": 200
      },
      {
        "tool": "press_key",
        "args": { "key": "enter" }
      },
      {
        "tool": "screenshot",
        "args": {}
      }
    ]
  }
}
```

**Example with fast paste input (recommended for long text):**
```json
{
  "tool": "run_workflow",
  "args": {
    "steps": [
      {
        "tool": "execute_command",
        "args": { "command": "gnome-terminal" },
        "wait_ms": 1500
      },
      {
        "tool": "type_text",
        "args": { "text": "echo 'Long text here' && python script.py", "use_paste": true },
        "wait_ms": 200
      },
      {
        "tool": "press_key",
        "args": { "key": "enter" }
      },
      {
        "tool": "screenshot",
        "args": {}
      }
    ]
  }
}
```

## Fast Text Input with `use_paste` Parameter

The `type_text` tool now supports a `use_paste` parameter for significantly faster text input, especially useful for long strings or commands:

### How It Works
- **`use_paste=True`:** Copies text to clipboard and pastes using Ctrl+V (Linux/Windows) or Cmd+V (macOS)
  - ⚡ **Much faster** for long text (especially important for automation)
  - ✓ **Platform-aware** (automatically uses correct hotkey)
  - ✓ **Clipboard-safe** (saves and restores original clipboard content)

- **`use_paste=False` (default):** Character-by-character typing via pyautogui
  - ✓ Works in all applications (including games)
  - Can be slow for long text strings
  - Controllable via `interval` parameter for game input

### Use Cases
- **Terminal commands:** Use `use_paste=True` for faster script input
- **Form filling:** Use `use_paste=True` for long text entries
- **Game input:** Use `use_paste=False` (default) for realistic character-by-character input
- **Credentials:** Consider security implications when pasting sensitive data

### Example: Fast Terminal Input
```python
# Slow (character-by-character)
type_text("python train_model.py --epochs 100 --lr 0.001")

# Fast (clipboard paste)
type_text("python train_model.py --epochs 100 --lr 0.001", use_paste=True)
```

### In Workflows
```json
{
  "tool": "type_text",
  "args": {
    "text": "long command here",
    "use_paste": true
  }
}
```

## Development Workflow

When working on this project, follow this pattern:

### 1. Understanding a New Feature
- Read the relevant tool file in `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/`
- Check the corresponding test file in `apps/ai-gaming-agent-mcp/tests/`
- Review the documentation in `docs/`

### 2. Making Changes
- Edit tool implementation (e.g., `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/workflow.py`)
- Update tool registry in `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/server.py`
- Update tool exports in `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/__init__.py`
- Add unit tests in `apps/ai-gaming-agent-mcp/tests/test_*.py`
- Add integration tests if GUI interaction needed in `apps/ai-gaming-agent-mcp/tests/integration/`

### 3. Validating Changes
```bash
# Unit tests (no display required - runs in CI)
(cd apps/ai-gaming-agent-mcp && uv run pytest tests/ --ignore=tests/integration -v)

# Integration tests (requires display - CI job `gui`)
(cd apps/ai-gaming-agent-mcp && uv run pytest tests/integration -v)

# Linting and type checking
(cd apps/ai-gaming-agent-mcp && uv run ruff check src tests)
```

### 4. Important Notes
- **HTTP Server:** Default transport is HTTP/SSE (set in `cli.py` `cmd_serve()`)
- **MCP Server API:** `server.py` registers handlers through the `Server(...)` constructor - `on_list_tools=_list_tools`, `on_call_tool=_call_tool`, each called as `(ctx, params)`. mcp 2 has no `@server.list_tools()` / `@server.call_tool()` decorators, so a new tool is a `TOOL_DEFINITIONS` entry plus a `TOOL_HANDLERS` mapping, never a decorated function
- **Lazy Imports:** GUI modules (pyautogui, PIL) use lazy imports to avoid breaking CI
- **VLM Optional:** `analyze_screen` returns error if Ollama not configured
- **Workflow Engine:** All tools must be callable from `_get_tool_handler()` in `workflow.py`
- **Fast Text Input:** Use `type_text(..., use_paste=True)` for clipboard-based fast input when typing long strings or commands
