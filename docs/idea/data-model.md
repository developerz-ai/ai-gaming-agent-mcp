# Data model

> established by the developerz.ai maintainer agent for the maintainers of this repository from what onboarding read and ran in this repo, then owned by
> its maintainers. Correct it in place; setup never overwrites a page that exists.

`apps/ai-gaming-agent-mcp/src/ai_gaming_agent/config.py` defines Pydantic `server`, `vlm`, `security`, and `features` settings. Settings can be stored as local JSON, written with private POSIX modes. Nested environment settings use the `GAMING_AGENT_` prefix and `__` separator. No database is needed for setup, dev, or checks.
