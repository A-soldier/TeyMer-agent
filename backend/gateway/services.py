"""运行生命周期：把智能体流式输出包装为 SSE 响应。"""

from __future__ import annotations

import json

from sse_starlette.sse import EventSourceResponse

from teymer.client import TeyMerClient


async def sse_run(
    client: TeyMerClient,
    message: str,
    thread_id: str,
    *,
    user_id: str | None = None,
    model_name: str | None = None,
    thinking_enabled: bool = True,
    subagent_enabled: bool = False,
) -> EventSourceResponse:
    async def gen():
        async for evt in client.stream(
            message,
            thread_id,
            user_id=user_id,
            model_name=model_name,
            thinking_enabled=thinking_enabled,
            subagent_enabled=subagent_enabled,
        ):
            yield {"event": evt.event, "data": json.dumps(evt.data, ensure_ascii=False, default=str)}

    return EventSourceResponse(gen())
