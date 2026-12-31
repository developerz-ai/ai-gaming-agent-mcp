# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Repository brain for AI Gaming Agent: an MCP server for remote PC automation. Package version: **0.2.0**.

## Non-negotiable rules

| Rule | Requirement |
|------|-------------|
| Gate | `bin/check` is the gate. Red is not a pull request; fix the cause. |
| Verify | Run the narrowest relevant check first; the harness runs the full gate after all editors finish. |
| Tests | Reproduce a bug with a failing test before fixing it. Never delete or weaken a test to get green. |
| Guards | Never silence a lint, type, test, or security guard. A machine-enforced rule wins. |
| Disclosure | Agents are bots; disclose that in usernames and every comment. Never impersonate a human. |
| Merge gates | CI, review verdict, and branch protection decide merges. Never merge around red or missing gates; never self-approve. |
| Bot etiquette | Never argue with or reply to another bot. Act on dependency-bot PRs like any other PR. |
| Checkout | One checkout and branch. Never create a worktree; the harness owns commits, pushes, and PRs. |
| File ownership | Edit only your assigned paths; report other required paths instead of touching them. |
| Credentials | Resolve secrets from the vault at point of use. Never expose them in context, logs, comments, or commits. |
| Scope | Do one task. Report unrelated defects separately; do not bundle them. |
| Change discipline | Read before editing; make the smallest correct change; keep files under 500 LOC. |
| Tool changes | Follow `.claude/agents/mcp-tools.md`: registry, export, workflow dispatch, tests, and docs stay aligned. |
| GUI imports | Keep PyAutoGUI/Pillow-heavy imports lazy so CI needs no display. |
| Tool results | Return dictionaries with consistent `success` and `error` keys. |

## Project Overview

AI Gaming Agent is a distributed automation system where a Master Claude instance controls multiple remote gaming PCs through MCP (Model Context Protocol) servers. The primary use case is autonomous game account leveling across multiple machines simultaneously.

**Current State:** Core implementation complete with MCP server, HTTP/SSE transport, CLI, and 23 tools including workflow automation.

## Architecture

```
Master Claude (Orchestrator)
    ↓ MCP Protocol (JSON-RPC over HTTP/SSE + Bearer Token Auth)
    ├─→ PC #1 (HTTP Server :8765) ─→ PyAutoGUI + Optional Local VLM + Workflow Engine
    ├─→ PC #2 (HTTP Server :8765) ─→ PyAutoGUI + Optional Local VLM + Workflow Engine
    └─→ PC #N (HTTP Server :8765) ─→ PyAutoGUI + Optional Local VLM + Workflow Engine
```

**Three Deployment Options:**
- **Option A (Simplest):** Claude analyzes all screenshots, gaming PCs are simple executors
- **Option B (Recommended):** Hybrid - Claude for high-level decisions, local VLM for fast visual processing
- **Option C (Privacy):** Fully local orchestrator (e.g., Qwen3-72B), no cloud APIs

## Stack

| Area | Declared stack |
|------|----------------|
| Language | Python >=3.12 |
| Package/build | uv, Hatchling |
| MCP | `mcp>=2.3.0,<3` |
| HTTP | FastAPI >=0.115, `uvicorn[standard]` >=0.32 |
| Automation | PyAutoGUI >=0.9.54, Pillow >=10, pyperclip >=1.8 |
| Configuration | Pydantic >=2, pydantic-settings >=2 |
| System | screeninfo >=0.8.1, psutil >=6 |
| VLM (optional) | Ollama >=0.4 via the `vlm` extra |
| Quality | Ruff >=0.8; pytest >=8, pytest-asyncio >=0.24, and `httpx>=0.27.0` via the `dev` extra |
| Integration extra | pytest, pytesseract >=0.3.10, and `httpx>=0.27.0` |

Ruff targets Python 3.12, line length 120, and selects `E,F,I,W` (ignoring `E501`). Pytest uses `asyncio_mode = "auto"`, `testpaths = ["tests"]`, and the `integration` marker.

## Project Structure

The application lives in `apps/ai-gaming-agent-mcp/` - its own uv project with its own
`pyproject.toml`, `uv.lock`, `src/` and `tests/`. Every uv/pytest/ruff command below runs
from that directory (`(cd apps/ai-gaming-agent-mcp && <command>)`); the repository root only
registers the app as a uv workspace member.

Per-file responsibilities: [`docs/agent-reference/project-layout.md`](docs/agent-reference/project-layout.md), read it to find or add a file.

## Finding code: ulsp

Ask the `ulsp` MCP server before a grep and read loop: `explore` for where something is and how it works, `relations` for who calls it. Before you change a symbol run `impact`, and fix the cause its callers share. Grep stays right for strings, comments and config.

## Commands

| Command | Purpose |
|---------|---------|
| `bin/setup` | Install Linux GUI/OCR prerequisites when possible (see the `gui` job in `.github/workflows/ci.yml`), install pinned `uv` when needed, and run `uv sync --extra dev`. |
| `bin/dev` | Run the HTTP server under `xvfb-run` on `127.0.0.1:8765` with the development password. |
| `bin/check` | **The gate:** runs Ruff, unit tests, and strict GUI/OCR tests on an isolated Xvfb display. The script owns the exact commands and exit codes. |
| `bin/stop` | Stop the development stack; currently a no-op. |

CLI entry point: `gaming-agent`. Common subcommands are `gaming-agent init --password secret`, `gaming-agent serve` (HTTP by default), `gaming-agent serve --transport stdio`, and `gaming-agent config`.

Copy-paste uv commands, running the server, and the config file with every default: [`docs/agent-reference/commands-and-configuration.md`](docs/agent-reference/commands-and-configuration.md).

## MCP tools (23)

| Category | Tools |
|----------|-------|
| Screen | `screenshot`, `get_screen_size` |
| Mouse | `click`, `double_click`, `move_to`, `drag_to`, `scroll`, `get_mouse_position` |
| Keyboard | `type_text` (with `use_paste` for fast input), `press_key`, `hotkey` |
| File | `read_file`, `write_file`, `list_files`, `upload_file`, `download_file` |
| System | `execute_command`, `get_system_info`, `list_windows`, `focus_window` |
| Workflow | `run_workflow`, `demo_terminal_workflow` |
| VLM | `analyze_screen` (optional Ollama integration) |

The registry in `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/server.py` and exports in `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools/__init__.py` must remain aligned. Workflow details and `type_text(..., use_paste=True)` guidance live in `docs/workflow.md`; the API reference lives in `docs/tools.txt`.

## HTTP/SSE Transport (Remote Control)

The server supports both **stdio** (for parent MCP) and **HTTP/SSE** (for remote clients) transports:

### Security
- Password stored in `~/.gaming-agent/config.json`
- All HTTP requests require Bearer token authentication
- Health endpoint requires no authentication
- Enforce HTTPS in production

### Transports

| Transport | Interface | Authentication |
|-----------|-----------|----------------|
| HTTP/SSE (CLI default) | `GET /mcp` for SSE; `POST /mcp/messages` for messages | Bearer token required. Empty configured password rejects requests with 403; wrong token returns 401. |
| Health | `GET /health` | None; returns the status and current package version. |
| stdio | Standard input/output MCP transport | Managed by the parent MCP client. |

Use HTTPS in production. The HTTP server exposes GUI automation on the configured bind address and port.

## Workflow tools and making changes

Read [`docs/agent-reference/workflows-and-changes.md`](docs/agent-reference/workflows-and-changes.md) before you change the workflow tools or `type_text`, or add a tool: examples, `use_paste`, and the change-and-validate steps.

## Testing

| Suite | Command | Environment |
|-------|---------|-------------|
| Unit/CI | `uv run pytest tests/ --ignore=tests/integration -v` | No display required. |
| Integration | `uv run pytest tests/integration -v` | Real or isolated display; OCR cases require Tesseract. |
| Gate | `bin/check` | Local; the script defines what it runs. |

Use `bin/check` to run the same integration tests as CI's `gui` job without touching your desktop. Before running GUI or OCR tests directly, read `.claude/skills/integration-gui/SKILL.md`.

### Unit Tests (CI)
- Run in GitHub Actions on every push/PR
- Test config, file operations, tool interfaces
- No display required
- Command: `(cd apps/ai-gaming-agent-mcp && uv run pytest tests/ --ignore=tests/integration -v)`

### Integration Tests (CI job `gui`)
- Real mouse, keyboard, windows, screenshots and OCR, on Xvfb with openbox and xterm (`.github/workflows/ci.yml` has the exact setup)
- Without a display they skip locally. In CI nothing may skip: a missing display, terminal or tesseract fails the job (`tests/integration/conftest.py`)
- Command: `(cd apps/ai-gaming-agent-mcp && uv run pytest tests/integration -v)`. Run on your own desktop, it moves your mouse and types into the focused window

## Specialist instructions

| Source | Use it for |
|--------|------------|
| `.claude/agents/mcp-tools.md` | MCP tool registry, handlers, workflow dispatch, tests, and tool documentation. |
| `.claude/skills/verify-change/SKILL.md` | The repository gate and its required install/run/check/stop workflow. |
| `.claude/skills/integration-gui/SKILL.md` | Real-display GUI and OCR integration tests. |

These files are authoritative for their areas; do not duplicate their detailed rules here.

## Documentation

| Path | Contents |
|------|----------|
| `README.md` | Project overview and quick start. |
| `docs/workflow.md` | Workflow concepts, `run_workflow`, terminal demo, and fast paste input. |
| `docs/tools.txt` | MCP tool API reference. |
| `docs/configuration.md` | Configuration and VLM setup. |
| `docs/testing.md` | Unit, integration, and CI testing guide. |
| `docs/integration-testing.md` | GUI and OCR integration testing. |
| `docs/architecture.txt` | System design. |
| `docs/security.txt` | Security practices. |
| `docs/README.md` | Documentation index. |
| `apps/ai-gaming-agent-mcp/examples/terminal_demo.py` | Standalone Python script for terminal workflow demo. |
| `apps/ai-gaming-agent-mcp/idea.md` | Full architecture specification. |

## Code Standards

- Python 3.12+
- Type hints on all functions
- ruff for linting
- Lazy imports for GUI modules (avoid breaking CI)
- Files under 500 LOC
- Security: path validation, command blocklist
- All new tools must be documented in `docs/tools.txt`
- All new features must have unit tests + integration tests (if GUI-related)
