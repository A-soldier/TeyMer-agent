# Contributing

Thanks for your interest in contributing to TeyMer!

## Development setup

```bash
# Backend (Python 3.12+)
cd backend
python -m venv .venv
.venv/Scripts/python -m pip install -e ".[dev]"   # Windows
# .venv/bin/pip install -e ".[dev]" on Unix

# Frontend (Node 22+)
cd frontend
npm install
```

## Tests

Backend tests are offline (no API keys required):

```bash
cd backend
.venv/Scripts/python -m pytest -q
```

Frontend:

```bash
cd frontend
npm run build    # type check + production build
```

## Conventions

- Every feature/fix ships with a unit test under `backend/tests/`.
- Run `ruff check` / `ruff format` before pushing.
- Keep code comments and LLM system prompts in English; user-facing UI/docs in Chinese (with an English `README.md`).

## Pull requests

1. Open an issue first to discuss significant changes.
2. Keep PRs focused and small.
3. Ensure CI passes (backend tests + frontend build).
