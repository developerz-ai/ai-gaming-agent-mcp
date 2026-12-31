# Architecture

> established by the developerz.ai maintainer agent for the maintainers of this repository from what onboarding read and ran in this repo, then owned by
> its maintainers. Correct it in place; setup never overwrites a page that exists.

`apps/ai-gaming-agent-mcp/src/ai_gaming_agent/cli.py` loads settings and selects a transport. `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/http_server.py` adds FastAPI and SSE around the shared MCP registry in `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/server.py`. Tool handlers live in `apps/ai-gaming-agent-mcp/src/ai_gaming_agent/tools`; GUI and Ollama imports stay lazy.
