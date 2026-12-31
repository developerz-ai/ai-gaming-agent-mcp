# API

> established by the developerz.ai maintainer agent for the maintainers of this repository from what onboarding read and ran in this repo, then owned by
> its maintainers. Correct it in place; setup never overwrites a page that exists.

`apps/ai-gaming-agent-mcp/src/ai_gaming_agent/http_server.py` exposes public `GET /health`, Bearer-authenticated `GET /mcp` for legacy SSE and `POST /mcp/messages` for client messages. Host and Origin allow-lists protect the MCP endpoints. `docs/tools.txt` describes the shared tool surface.
