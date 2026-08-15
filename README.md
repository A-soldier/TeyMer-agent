# TeyMer · 天冥

**An agent that thinks and gets things done.**

TeyMer doesn't just answer questions — it actually does the work: reads and writes files, runs commands, searches the web, writes code, generates reports and slide decks, analyzes data, and hands you real deliverables.

## Features

- **Agent loop** — LangGraph/LangChain-powered agent with 20 middlewares (sandbox, summarization, skill activation, long-term memory, loop detection, token budget, read-before-write, clarification, …)
- **Sandbox** — local / Docker / E2B / AIO execution with bash, file read/write, glob, grep, str_replace
- **Skills** — progressive `SKILL.md` loading + `/skill-name` activation (11 built-in skills: research, report, data analysis, PPT, web page, charts, …)
- **Web search** — Tavily / DuckDuckGo / Serper / Exa / Firecrawl
- **Long-term memory** — sqlite / mem0 / honcho backends, remembers across sessions
- **Subagents** — general-purpose + bash, background parallel delegation with token/turn caps
- **MCP** — stdio / HTTP tool integration
- **IM channels** — Telegram / Feishu (Lark) / DingTalk
- **Scheduled tasks** — once / cron
- **Auth** — local password (bcrypt + JWT cookie) with a no-auth fallback
- **Web UI** — Next.js chat interface (login / sessions / streaming / files / memory / skills)

## Tech stack

- Backend: Python 3.12+, LangGraph, LangChain, FastAPI, SQLAlchemy, SQLite
- Frontend: Next.js 16, React 19, TypeScript
- Deploy: Docker Compose

## Quick start

### 1. Configure

```bash
cp config.example.yaml config.yaml   # edit: add your model API key
cp .env.example .env                 # add model / search / Telegram keys
```

### 2. Install

```bash
cd backend
python -m venv .venv                # Python 3.12+
.venv/Scripts/python -m pip install -e ".[dev]"   # Windows
# or on macOS/Linux: .venv/bin/pip install -e ".[dev]"
```

### 3. Test

```bash
cd backend
.venv/Scripts/python -m pytest -q   # Windows (.venv/bin/python on Unix)
```

### 4. Run

```bash
# Gateway (port 8001)
cd backend && .venv/Scripts/python -m uvicorn gateway.app:app --host 127.0.0.1 --port 8001

# Frontend (port 3000, proxies /api to the Gateway) — in another terminal
cd frontend && npm install && npm run dev
```

Open http://localhost:3000 (first visit prompts you to create an admin; set `TEYMER_AUTH_DISABLED=1` in `.env` to skip auth).

Headless CLI:

```bash
cd backend && .venv/Scripts/python -m teymer.cli --print "Summarize this repo"
```

Docker (experimental — not yet verified in a real Docker environment):

```bash
docker compose -f docker/docker-compose.yaml up --build
```

## Directory layout

```
teymer/
├── config.example.yaml   # config template → copy to config.yaml
├── backend/              # Python backend (teymer framework + gateway app)
├── frontend/             # Next.js frontend
├── skills/               # built-in skills (SKILL.md)
└── docker/               # docker-compose
```

## Security

By default the agent runs in a **local sandbox on your host**, which means it can execute commands and modify files. Keep it on a trusted, loopback-only network. Do not expose it to the public internet without an auth/network gateway in front of it. See [SECURITY.md](SECURITY.md).

## License

[MIT](LICENSE)
