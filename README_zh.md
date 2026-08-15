# TeyMer · 天冥

**一个会思考、也会执行的智能体。**

它不只是回答问题——它会真正动手：读文件、跑命令、搜索网络、写代码、生成报告与 PPT、做数据分析，并把结果作为可交付的文件交给你。

## 它能做什么

- **智能体循环**：LangGraph/LangChain 驱动的智能体，带 20 个中间件（沙箱、摘要压缩、技能激活、长期记忆、循环检测、token 预算、read-before-write、澄清中断等）
- **沙箱执行**：本地 / Docker / E2B / AIO 四种执行环境，bash / 文件读写 / glob / grep / str_replace
- **技能**：`SKILL.md` 渐进加载 + `/技能名` 激活，内置研究、报告、数据分析、PPT、网页、图表等 11 个技能
- **网页搜索**：Tavily / DuckDuckGo / Serper / Exa / Firecrawl 五种
- **长期记忆**：sqlite / mem0 / honcho 三种后端，跨会话记住你的偏好
- **子智能体**：general-purpose + bash 两类，后台并行委派，带 token/turn 上限与状态合约
- **MCP**：stdio / HTTP 工具接入
- **IM 渠道**：Telegram + 飞书 + 钉钉
- **定时任务**：once / cron，复用同一运行生命周期
- **鉴权**：本地密码（bcrypt + JWT cookie）+ 无鉴权回退
- **前端**：Next.js 聊天界面（登录 / 会话 / 流式 / 文件 / 记忆 / 技能）

## 技术栈

- 后端：Python 3.12+、LangGraph、LangChain、FastAPI、SQLAlchemy、SQLite
- 前端：Next.js 16、React 19、TypeScript
- 部署：Docker compose

## 目录结构

```
teymer/
├── config.example.yaml   # 配置模板 → 复制为 config.yaml
├── backend/              # Python 后端（teymer 框架 + gateway 应用层）
├── frontend/             # Next.js 前端
├── skills/               # 内置技能（SKILL.md）
└── docker/               # docker-compose
```

## 快速开始

### 1. 配置

```bash
cp config.example.yaml config.yaml   # 然后编辑，填入模型 API Key
cp .env.example .env                 # 填入模型 / 搜索 / Telegram 密钥
```

### 2. 安装

```bash
cd backend
py -3.13 -m venv .venv               # 创建虚拟环境
.venv/Scripts/python -m pip install -e ".[dev]"
```

### 3. 测试

```bash
cd backend
.venv/Scripts/python -m pytest -q
```

### 4. 运行

```bash
# 启动 Gateway（端口 8001）
cd backend && .venv/Scripts/python -m uvicorn gateway.app:app --host 127.0.0.1 --port 8001

# 另开一个终端，启动前端（端口 3000，自动代理 /api 到 Gateway）
cd frontend && npm run dev
```

浏览器访问 http://localhost:3000 （首次会引导初始化管理员，或在 `.env` 设 `TEYMER_AUTH_DISABLED=1` 跳过登录）。

也可用无头 CLI：

```bash
cd backend && .venv/Scripts/python -m teymer.cli --print "总结这个仓库"
cd backend && .venv/Scripts/python -m teymer.cli --json "你好"   # 按行输出流事件
```

Docker 部署：`docker compose -f docker/docker-compose.yaml up --build`。

## 术语表

会话（thread）、文件（artifact）、智能体（agent）、技能（skill）、工具（tool）、记忆（memory）、工作区（workspace）、子智能体（subagent）。

## 许可证

MIT
