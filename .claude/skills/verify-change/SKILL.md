---
description: Prove a change in developerz-ai/ai-gaming-agent-mcp before committing or opening a pull request — the repo's own install, run and check commands. Use before every commit.
applies: [python]
---

# Verify a change in developerz-ai/ai-gaming-agent-mcp

> House skill — owned by this repository's maintainers, and written from this
> repository’s own detected commands. Correct it in place; a skill that exists is
> never overwritten.

## The one gate

`bin/check` is the local gate for Ruff, unit tests, and strict GUI/OCR tests.
CI runs those checks directly in `.github/workflows/ci.yml`, not via `bin/check`.
The clean-home uv bootstrap smoke stays in CI because it verifies fresh-machine provisioning.

| Step | Command | What it is |
|------|---------|------------|
| install | `bin/setup` | Installs missing Linux GUI/OCR packages when possible, bootstraps pinned uv when needed, and runs `uv sync --extra dev`. Environment preparation failures exit 75. |
| run | `bin/dev` | starts (from `apps/ai-gaming-agent-mcp`) `uv run gaming-agent serve --transport http --host 127.0.0.1 --port 8765 --password onboarding-check` in the foreground — it preflights the port (exit 0 only when /health answers with this checkout's own healthy payload, exit 75 when anything else holds the port), then takes a display: a DISPLAY that accepts an authenticated X connection, else xvfb-run, else a hand-rolled Xvfb on a free :90–:120 with a generated authority cookie (exit 75 when no display is available). It tears down the server, the virtual display and its temp files when it exits — start it in the background when you need a running stack |
| prove | `bin/check` | Syncs `dev` only for Ruff and unit pytest (excluding integration), as CI's `test` job does. Then syncs `dev` and `integration` for `pytest tests/integration -v` on isolated Xvfb with openbox and CI's Xresources. Any GUI skip fails, as in CI. |
| stop | `bin/stop` | true — stops the stack when your session ends — do not stop it yourself mid-task. `bin/dev` cleans up its own server and virtual display when it exits, so `bin/stop` has nothing left to stop |

## Rules

- Run every command from the repo root — the scripts `cd` there themselves.
- `bin/check` red is not a pull request. Fix the cause, never silence the gate.

## Exit codes `bin/check` must use

Whatever runs this gate before a commit (a hook, CI, an agent) has to tell a FAILING
change from a gate it could not run — otherwise correct work is thrown away as if it were
red. Exit 1 cannot carry that difference, so one code is reserved:

| Exit | Means | What the caller does |
|------|-------|----------------------|
| 0 | the change passes | commit it |
| 75 | a required resource was unavailable, so the gate could not finish grading | refuse the commit and fix the environment |
| any other non-zero | the gate ran and the change is red | refuse the commit, and blame the change |

- Reserve 75 for unavailable prerequisites: no runnable uv, failed dependency sync,
  missing GUI tools or font, or failure to start the isolated display and window manager.
- Ruff or pytest failures exit 1. CI runs the checks directly and has no exit-75 channel.
- Changed a dependency? Re-run `bin/setup` before `bin/check`, or you are proving a stale tree.
- Add the test that fails first, then the fix — a green run that never went red proves nothing.
