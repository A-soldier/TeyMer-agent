"""钉钉渠道（Stream 推送 WebSocket，简化版）。

依赖 dingtalk-stream（可选）：``pip install dingtalk-stream``。
需在 config.yaml 启用 ``channels.dingtalk`` 并设置 ``DINGTALK_CLIENT_ID`` / ``DINGTALK_CLIENT_SECRET``。
"""

from __future__ import annotations

import logging

from teymer.client import TeyMerClient

logger = logging.getLogger(__name__)


async def start_dingtalk_channel(client_id: str, client_secret: str, allowed_users: list[str] | None = None) -> None:
    try:
        import dingtalk_stream  # noqa: F401
    except ImportError:
        logger.error("缺少 dingtalk-stream，请先 pip install dingtalk-stream")
        return

    client = TeyMerClient()

    def handle_message(incoming) -> None:
        data = incoming.data or {}
        user_id = str(data.get("senderStaffId", "") or "")
        text = str(data.get("text", {}).get("content", "") or "")
        if allowed_users and user_id not in allowed_users:
            return
        import asyncio

        async def _reply():
            reply = await client.achat(text, thread_id=f"dingtalk-{user_id}", user_id=user_id)
            logger.info("[钉钉] 回复（示例）：%s", reply[:80])

        asyncio.ensure_future(_reply())

    try:
        from dingtalk_stream import ChatbotHandler, StreamClient

        handler = ChatbotHandler()
        handler.register("chatbot_message", handle_message)
        StreamClient(client_id, client_secret, handler).start_forever()  # 阻塞
    except Exception:  # noqa: BLE001
        logger.exception("钉钉渠道启动失败")
