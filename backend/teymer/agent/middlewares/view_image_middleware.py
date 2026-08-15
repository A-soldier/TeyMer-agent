"""ViewImageMiddleware —— 把已记录图片以 base64 注入模型（视觉模型）。"""

from __future__ import annotations

import base64
from pathlib import Path

from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import HumanMessage

from teymer.agent.state import ThreadState


class ViewImageMiddleware(AgentMiddleware):
    state_schema = ThreadState

    async def abefore_model(self, state, runtime):
        viewed = state.get("viewed_images") or {}
        if not viewed:
            return None
        parts: list[dict] = []
        for meta in viewed.values():
            actual = meta.get("actual_path")
            if not actual:
                continue
            try:
                b64 = base64.b64encode(Path(actual).read_bytes()).decode()
            except OSError:
                continue
            mime = meta.get("mime_type", "image/png")
            parts.append({"type": "image_url", "image_url": {"url": f"data:{mime};base64,{b64}"}})
        if not parts:
            return None
        return {"messages": [HumanMessage(content=parts)]}
