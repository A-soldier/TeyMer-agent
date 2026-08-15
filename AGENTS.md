# AGENTS.md

TeyMer（天冥）开发指引——一个会思考、会执行的智能体。

## 架构概览

- **`backend/teymer/`** —— 核心框架（导入 `teymer.*`）：
  - `config/` —— pydantic 配置模型 + YAML 加载 + 热重载单例（`get_app_config`）
  - `models/factory.py` —— `create_chat_model(name, thinking_enabled)` 工厂
  - `agent/` —— `factory.py::make_agent`（`create_agent` 组装）、`state.py::ThreadState`、`middlewares/`（20 个）
  - `sandbox/` —— `sandbox.py`（抽象接口）、`local/`（本地）、`remote.py`（Docker/E2B/AIO）、`tools.py`、`middleware.py`
  - `tools/` —— `tools.py::get_available_tools` 注册器 + `builtins/` + `search/`
  - `skills/` `mcp/` `memory/` `subagents/` `persistence/` `runtime/` `scheduler/`
- **`backend/gateway/`** —— FastAPI 应用层（导入 `gateway.*`）
- **`backend/channels/`** —— IM 渠道（Telegram/飞书/钉钉）
- **`frontend/`** —— Next.js 前端（10 个 core 域 + 登录/聊天页）

依赖方向：`gateway` 导入 `teymer`，`teymer` 永不导入 `gateway`。

## 核心机制（关键约定）

1. **智能体图不是手写的**：用 `langchain.agents.create_agent(model, tools, middleware, system_prompt, state_schema, checkpointer)` 组装。
2. **中间件**：继承 `langchain.agents.middleware.AgentMiddleware`，钩子为
   `abefore_agent / aafter_agent / abefore_model / aafter_model / awrap_model_call / awrap_tool_call`，
   需设置 `state_schema` 类属性。`ClarificationMiddleware` 必须放最后。
3. **工具运行时注入**：工具函数用关键字参数 `*, runtime: Runtime`（`Runtime = ToolRuntime[dict, ThreadState]`，
   来自 `langchain.tools`），通过 `runtime.state` 读当前会话状态、`runtime.tool_call_id` 取工具调用 id。
4. **会话上下文**：`thread_id` / `user_id` 通过 `agent.ainvoke(input, config=..., context={...})` 的
   **`context=` 参数**传入，中间件从 `runtime.context` 读取（**不是** `config["context"]`）。
5. **状态**：`ThreadState(AgentState)` 叠加带 reducer 的通道（sandbox/artifacts/todos/goal/viewed_images/skill_context/token_usage）。
6. **持久化**：`runtime/checkpointer.py` 的 `InMemorySaver` 单例跨轮次保存会话状态；历史接口 `gateway/routers.py` 里的
   `get_thread_messages` 用 `checkpoint.get("channel_values")` 读（`aget` 返回 dict，**不是**带 `.channel_values` 属性的对象）。
7. **沙箱路径**：虚拟路径为 POSIX 语义（`/mnt/user-data/{workspace,uploads,outputs}`、`/mnt/skills`）；
   `LocalSandbox._resolve` 用 `PurePosixPath` 解析并拒绝目录穿越；`execute_command` 会先把 `/mnt/...` 翻译成真实路径，
   并把 `python` 指向后端 venv 的 Python。
8. **SSE**：后端 sse-starlette 用 `\r\n` 分隔；前端 `streamRun` 解析前先 `\r\n` → `\n`。

## 命令

```bash
cd backend
py -3.13 -m venv .venv && .venv/Scripts/python -m pip install -e ".[dev]"   # 安装
.venv/Scripts/python -m pytest -q                                             # 测试（TDD 强制）
.venv/Scripts/python -m ruff check .                                         # lint
.venv/Scripts/python -m ruff format .                                        # format
```

## 约定

- 代码注释与 LLM 系统提示词用英文；面向用户的 UI/文档用中文。
- 每个特性/修复必须带单元测试（`backend/tests/`）。
- 新增中间件/工具/配置段后，同步更新本文件与 `config.example.yaml`。
