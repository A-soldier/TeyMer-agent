"""记忆抽取：用 LLM 从对话中提取稳定的用户级事实。"""

from __future__ import annotations

from langchain_core.messages import HumanMessage, SystemMessage

from teymer.config.app_config import AppConfig
from teymer.models import create_chat_model

_EXTRACTION_PROMPT = """\
从以下对话中提取关于用户的、稳定的、描述性的事实（偏好、背景、技术栈、工作习惯等）。
只提取用户级、长期有效的信息；忽略一次性指令、临时约束、具体操作授权。
每行输出一条事实，以 "- " 开头；若无可提取的事实，输出 "(无)"。

对话：
{conversation}
"""


async def extract_memory_facts(messages: list, *, app_config: AppConfig | None = None) -> list[str]:
    """从消息列表提取事实，返回去重后的列表。"""
    config = app_config or __import__("teymer.config.app_config", fromlist=["get_app_config"]).get_app_config()
    conversation = "\n".join(
        f"{getattr(m, 'type', '?')}: {getattr(m, 'content', '')}" for m in messages[-20:]
    )
    model = create_chat_model(name=config.summarization.model, app_config=config)
    resp = await model.ainvoke(
        [SystemMessage(content="你是记忆抽取器。"), HumanMessage(content=_EXTRACTION_PROMPT.format(conversation=conversation))]
    )
    lines = []
    for line in str(resp.content).splitlines():
        line = line.strip().lstrip("-* ").strip()
        if line and line != "(无)":
            lines.append(line)
    # 去重保序
    return list(dict.fromkeys(lines))
