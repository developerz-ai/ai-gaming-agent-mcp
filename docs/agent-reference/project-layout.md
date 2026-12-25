# Project layout

Moved out of the root `CLAUDE.md`, which says when to read it.

## Project Structure

The application lives in `apps/ai-gaming-agent-mcp/` - its own uv project with its own
`pyproject.toml`, `uv.lock`, `src/` and `tests/`. Every uv/pytest/ruff command below runs
from that directory (`(cd apps/ai-gaming-agent-mcp && <command>)`); the repository root only
registers the app as a uv workspace member.

```
apps/ai-gaming-agent-mcp/
├── src/ai_gaming_agent/
│   ├── __init__.py              # Package version
│   ├── cli.py                   # CLI commands (serve, init, config)
│   ├── config.py                # Configuration management (JSON file)
│   ├── server.py                # MCP server implementation (stdio transport)
│   ├── http_server.py           # FastAPI + SSE HTTP server with Bearer token auth
│   └── tools/                   # 23 MCP tools
│       ├── screen.py            # screenshot, get_screen_size
│       ├── mouse.py             # click, move_to, drag_to, scroll
│       ├── keyboard.py          # type_text, press_key, hotkey
│       ├── files.py             # read/write/list/upload/download
│       ├── system.py            # execute_command, focus_window
│       ├── workflow.py          # run_workflow, demo_terminal_workflow
│       └── vlm.py               # analyze_screen (optional Ollama integration)
│
├── tests/
│   ├── test_config.py           # Unit tests for config
│   ├── test_tools.py            # Unit tests for tools
│   ├── test_http_server.py      # Unit tests for HTTP/SSE server
│   ├── test_workflow.py         # Unit tests for workflow tools
│   ├── test_vlm.py              # Unit tests for VLM tool
│   ├── test_cli.py              # Unit tests for CLI
│   ├── test_layout.py           # Layout pins (uv workspace, documented commands)
│   └── integration/             # GUI and OCR tests (CI job `gui`)
│       ├── test_gui_automation.py
│       ├── test_demo_workflow.py
│       └── test_full_workflow.py
```

### Repository structure

| Path | Responsibility |
|------|----------------|
| `pyproject.toml` | Repository root workspace manifest; registers the app as a member and is not a buildable project. |
| `bin/` | `setup`, `dev`, `check`, and `stop` helpers; each runs uv inside the app directory. |
| `docs/` | Documentation; see the Documentation index below. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/__init__.py` | Package version. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/cli.py` | CLI commands and transport selection. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/config.py` | Pydantic configuration and JSON persistence. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/server.py` | Stdio MCP server and tool registry. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/http_server.py` | FastAPI/SSE HTTP transport and authentication. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/screen.py` | Screen capture and dimensions. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/mouse.py` | Pointer control. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/keyboard.py` | Text and key input. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/files.py` | File operations and path validation. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/system.py` | Commands, processes, windows, and system information. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/workflow.py` | Workflow execution and tool dispatch. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/vlm.py` | Optional Ollama screen analysis. |
| `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/__init__.py` | Lazy public exports for MCP tools. |
| `apps/ai-gaming-agent-mcp/tests/test_*.py` | Unit tests: CLI, config, HTTP server, tools, VLM, and workflows. |
| `apps/ai-gaming-agent-mcp/tests/integration/` | Display-dependent GUI and OCR integration tests; CI runs them on a virtual display. |
