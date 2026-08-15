# TeyMer（天冥）—— 根目录任务编排
# 注意：本机若无 make，可直接使用 README_zh.md 中列出的 pip/npm 命令。

PY := cd backend && .venv/Scripts/python

.PHONY: check config install test lint format dev

check:
	@echo "检查依赖环境（Node.js 22+ / Python 3.12+）"
	@node --version || (echo "缺少 Node.js" && exit 1)
	@$(PY) --version || (echo "缺少 backend/.venv，请先: cd backend && py -3.13 -m venv .venv" && exit 1)

config:
	@test -f config.yaml || cp config.example.yaml config.yaml && echo "已生成 config.yaml，请填入模型 API Key"

install:
	cd backend && py -3.13 -m venv .venv && .venv/Scripts/python -m pip install -e ".[dev]"
	cd frontend && npm install

test:
	$(PY) -m pytest -q

lint:
	$(PY) -m ruff check backend

format:
	$(PY) -m ruff format backend

dev:
	@echo "启动 Gateway（:8001）与前端（:3000）—— Phase 5/6 实装"
