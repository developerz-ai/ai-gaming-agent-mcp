# Deployment

> established by the developerz.ai maintainer agent for the maintainers of this repository from what onboarding read and ran in this repo, then owned by
> its maintainers. Correct it in place; setup never overwrites a page that exists.

Install on the target gaming PC from the package subdirectory documented in `README.md`. Actual desktop automation needs a logged-in graphical session; the local `bin/dev` launcher can use Xvfb and binds to loopback by default. Keep remote HTTP/SSE on a private network and terminate TLS at a proxy, as documented in `README.md`.

Verified locally: setup created a fresh Python environment, the dev health probe returned HTTP 200, and `bin/stop` exited zero twice after launcher shutdown. The first setup attempt exited 75 because uv was absent; installing uv with pipx resolved it. No credentials were requested.
