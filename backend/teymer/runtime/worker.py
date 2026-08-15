"""run_agent —— 唯一的执行路径：构建智能体、流式执行、发布事件。"""

from __future__ import annotations

import logging
from typing import Any

from langchain_core.messages import AIMessage, ToolMessage

from teymer.agent.factory import make_agent
from teymer.config.app_config import AppConfig, get_app_config
from teymer.runtime.run_manager import RunManager, RunRecord
from teymer.runtime.stream_bridge import StreamBridge

logger = logging.getLogger(__name__)


def _serialize_message(msg) -> dict:
    data: dict[str, Any] = {"type": msg.type, "content": msg.content}
    if isinstance(msg, ToolMessage):
        data["tool_call_id"] = getattr(msg, "tool_call_id", None)
    if isinstance(msg, AIMessage) and getattr(msg, "tool_calls", None):
        data["tool_calls"] = msg.tool_calls
    return data


def serialize_state(state: dict) -> dict:
    """把 state 转成可 JSON 序列化的字典（消息转 dict）。"""
    out: dict[str, Any] = {}
    for key, val in state.items():
        if key == "messages":
            out[key] = [_serialize_message(m) for m in (val or [])]
        else:
            out[key] = val
    return out


async def run_agent(
    bridge: StreamBridge,
    run_manager: RunManager,
    record: RunRecord,
    *,
    thread_id: str,
    messages: list,
    user_id: str | None = None,
    model_name: str | None = None,
    thinking_enabled: bool = True,
    subagent_enabled: bool = False,
    is_plan_mode: bool = False,
    app_config: AppConfig | None = None,
) -> None:
    config: dict[str, Any] = {"configurable": {"thread_id": thread_id}}
    if model_name:
        config["configurable"]["model_name"] = model_name
    config["configurable"]["thinking_enabled"] = thinking_enabled
    config["configurable"]["subagent_enabled"] = subagent_enabled
    config["configurable"]["is_plan_mode"] = is_plan_mode
    if app_config is not None:
        config["configurable"]["app_config"] = app_config

    run_manager.set_status(record.run_id, "running")
    try:
        agent = make_agent(config)
        async for chunk in agent.astream(
            {"messages": messages},
            config=config,
            context={"thread_id": thread_id, "user_id": user_id},
            stream_mode="values",
        ):
            bridge.publish(record.run_id, "values", serialize_state(chunk))
        run_manager.set_status(record.run_id, "success")
    except Exception as exc:  # noqa: BLE001 - 记录到运行状态
        logger.exception("运行失败 %s", record.run_id)
        run_manager.set_status(record.run_id, "error", error=str(exc))
        bridge.publish(record.run_id, "error", {"message": str(exc)})
    finally:
        bridge.publish_end(record.run_id)
