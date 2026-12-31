# Standards

> established by the developerz.ai maintainer agent for the maintainers of this repository from what onboarding read and ran in this repo, then owned by
> its maintainers. Correct it in place; setup never overwrites a page that exists.

| Rule | Enforcement |
| --- | --- |
| Keep lint and headless unit tests green; add a failing regression before fixing a bug; do not weaken guards. | `bin/check` and the `test` job of `.github/workflows/ci.yml`; regression discipline is reviewed. |
| Keep the uv lockfile and resolution in the app; preserve both workspace declarations. | `apps/ai-gaming-agent-mcp/tests/test_layout.py`. |
| Keep lifecycle commands aligned with CI and preserve exit 75 for unreachable environments. | `apps/ai-gaming-agent-mcp/tests/test_bin_scripts.py`. |
| Keep public contracts, tool registration, workflow dispatch, and GUI lazy loading aligned. | `apps/ai-gaming-agent-mcp/tests/test_tools.py`, `apps/ai-gaming-agent-mcp/tests/test_workflow.py`, and review against `docs/tools.txt`. |
| Preserve transport authentication and health behavior. | `apps/ai-gaming-agent-mcp/tests/test_http_server.py`. |
| Run GUI and OCR tests on an isolated display; no skips in CI. | `gui` in `.github/workflows/ci.yml` and `apps/ai-gaming-agent-mcp/tests/integration/conftest.py`. |
| Type functions, keep source files under 500 lines, and never disclose credentials or bypass merge gates. | `CLAUDE.md` and `.dz/maintainer/reviewer.md`; no standalone typecheck is configured. |

Local proof: Ruff passed, 413 unit tests passed, and 40 isolated GUI tests passed with one PyAutoGUI warning.
