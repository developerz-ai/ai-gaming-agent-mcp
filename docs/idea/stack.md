# Stack

> established by the developerz.ai maintainer agent for the maintainers of this repository from what onboarding read and ran in this repo, then owned by
> its maintainers. Correct it in place; setup never overwrites a page that exists.

`apps/ai-gaming-agent-mcp/pyproject.toml` and `apps/ai-gaming-agent-mcp/uv.lock` define Python 3.12+, uv, Hatchling, MCP 2, FastAPI/Uvicorn, PyAutoGUI, Pillow, and Pydantic. Ruff and pytest are development extras; `pytesseract` and Ollama belong to separate optional extras. `.github/workflows/ci.yml` provisions Python 3.12 and Linux GUI packages.
