# Security Policy

TeyMer is an agent that can **execute commands and read/write files** on the machine it runs on (the sandbox). Treat it like a remote shell.

## Keep it local and trusted

- The default sandbox mode (`local`) runs commands **directly on the host**. Only run it on a machine you trust, bound to `127.0.0.1`.
- Do **not** expose the Gateway or the frontend to the public internet without a strong authentication/authorization layer and network access control in front of it.
- If you need isolation, use the Docker / E2B / AIO sandbox providers instead of `local`.

## Secrets

- Never commit `config.yaml`, `.env`, or any runtime data directory (`.teymer/`, `.miniagent/`). These are already gitignored.
- Put API keys in `.env` or environment variables, never in code.
- In production, set `AUTH_JWT_SECRET` explicitly. If unset, TeyMer auto-generates a random secret and persists it locally — fine for single-user use, but set it explicitly when sharing a deployment.

## Reporting a vulnerability

Please report security issues privately to the maintainers rather than opening a public issue. Provide a clear description, reproduction steps, and affected version.
