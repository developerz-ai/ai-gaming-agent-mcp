# Commands and configuration

Moved out of the root `CLAUDE.md`, which says when to read it.

### Key Commands

```bash
# Development (run from the repository root; the app lives in apps/ai-gaming-agent-mcp)
(cd apps/ai-gaming-agent-mcp && uv sync --extra dev)    # Install dependencies
(cd apps/ai-gaming-agent-mcp && uv run ruff check src tests)    # Lint
(cd apps/ai-gaming-agent-mcp && uv run pytest tests/ --ignore=tests/integration -v)  # Unit tests (CI)
(cd apps/ai-gaming-agent-mcp && uv run pytest tests/integration -v)     # GUI tests (CI job `gui`; moves your mouse if run on your desktop)
(cd apps/ai-gaming-agent-mcp && uv run pytest tests/integration/test_full_workflow.py -v)  # Test complete workflow

# Running the server
gaming-agent init --password secret              # Create config
gaming-agent serve                               # Start HTTP/SSE server
gaming-agent serve --transport stdio             # Start stdio server (for parent MCP)
gaming-agent config                              # Show config

# Quick workflow test
(cd apps/ai-gaming-agent-mcp && uv run examples/terminal_demo.py --password secret)  # Run demo terminal workflow
```

## Configuration

Server configuration lives at `~/.gaming-agent/config.json`:

```json
{
  "server": {
    "host": "0.0.0.0",
    "port": 8765,
    "password": "your-secure-password",
    "allowed_hosts": ["localhost:*", "127.0.0.1:*", "[::1]:*"],
    "allowed_origins": ["http://localhost:*", "http://127.0.0.1:*", "http://[::1]:*"]
  },
  "vlm": {
    "enabled": false,
    "provider": "ollama",
    "model": "qwen2.5-vl:3b",
    "endpoint": "http://localhost:11434"
  },
  "security": {
    "allowed_paths": ["/home/user/games"],
    "blocked_commands": ["rm -rf", "format", "del /f", "mkfs"],
    "max_command_timeout": 30
  },
  "features": {
    "screenshot": true,
    "file_access": true,
    "command_execution": true,
    "mouse_control": true,
    "keyboard_control": true
  }
}
```

### Configuration defaults

Configuration is stored at `~/.gaming-agent/config.json`. Environment overrides use the `GAMING_AGENT_` prefix and `__` for nested fields, such as `GAMING_AGENT_SERVER__PORT`.

| Setting | Default | Note |
|---------|---------|------|
| `server.host` | `0.0.0.0` | Bind address. |
| `server.port` | `8765` | HTTP port. |
| `server.password` | empty string | Empty password causes HTTP authentication requests to be rejected with 403. |
| `server.allowed_hosts` | `["localhost:*", "127.0.0.1:*", "[::1]:*"]` | Host headers accepted by the MCP endpoints; loopback only by default. A remote PC must list its own host (e.g. `192.168.1.100:8765`) or every `/mcp` request is refused with 421. Override with `GAMING_AGENT_SERVER__ALLOWED_HOSTS` (JSON array value). |
| `server.allowed_origins` | `["http://localhost:*", "http://127.0.0.1:*", "http://[::1]:*"]` | Origin headers accepted by the MCP endpoints; loopback only by default. A disallowed Origin is refused with 403. Override with `GAMING_AGENT_SERVER__ALLOWED_ORIGINS` (JSON array value). |
| `vlm.enabled` | `false` | VLM is optional. |
| `vlm.provider` | `ollama` | Supported provider when enabled. |
| `vlm.model` | `qwen2.5-vl:3b` | Model name. |
| `vlm.endpoint` | `http://localhost:11434` | Ollama endpoint. |
| `security.allowed_paths` | `[]` | Empty means unrestricted file paths. |
| `security.blocked_commands` | `["rm -rf", "format", "del /f", "mkfs"]` | Command blocklist. |
| `security.max_command_timeout` | `30` | Seconds. |
| `features.screenshot` | `true` | Feature toggle. |
| `features.file_access` | `true` | Feature toggle. |
| `features.command_execution` | `true` | Feature toggle. |
| `features.mouse_control` | `true` | Feature toggle. |
| `features.keyboard_control` | `true` | Feature toggle. |

### HTTP Endpoint
- **URL:** `http://PC_IP:8765/mcp`
- **Auth:** Bearer token (configured password in config.json)
- **Protocol:** Server-Sent Events (SSE) for incoming messages + POST for outgoing messages
- **Health Check:** `GET http://PC_IP:8765/health` (no auth required)

### Starting HTTP Server
```bash
gaming-agent serve --transport http
# or use default (which is http)
gaming-agent serve
```

### Remote Connection Example
```bash
curl -H "Authorization: Bearer your-password" http://localhost:8765/health
# Returns: {"status": "ok", "version": "0.2.0"}
```
