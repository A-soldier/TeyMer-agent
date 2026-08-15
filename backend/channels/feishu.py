"""飞书 / Lark 渠道（WebSocket 长连接，简化版）。

依赖 lark-oapi（可选）：``pip install lark-oapi``。
需在 config.yaml 启用 ``channels.feishu`` 并设置 ``FEISHU_APP_ID`` / ``FEISHU_APP_SECRET``。
"""

from __future__ import annotations

import logging

from teymer.client import TeyMerClient

logger = logging.getLogger(__name__)


async def start_feishu_channel(app_id: str, app_secret: str, allowed_users: list[str] | None = None) -> None:
    try:
        import lark_oapi as lark
    except ImportError:
        logger.error("缺少 lark-oapi，请先 pip install lark-oapi")
        return

    client = TeyMerClient()

    def on_message(data, event) -> None:
        sender = getattr(getattr(event, "event", None), "sender", None)
        user_id = str(getattr(getattr(sender, "sender_id", None), "open_id", "") or "")
        content = str(getattr(getattr(event, "event", None), "message", None) or {}).get("content", "{}")
        if allowed_users and user_id not in allowed_users:
            return
        import json

        text = ""
        try:
            text = json.loads(content).get("text", "")
        except Exception:
            text = content
        import asyncio

        async def _reply():
            reply = await client.achat(text, thread_id=f"feishu-{user_id}", user_id=user_id)
            # 简化：复用 open_id 作为会话 id；实际回发需 im.message.reply_v1，这里仅演示入站处理
            logger.info("[飞书] 回复（示例）：%s", reply[:80])

        asyncio.ensure_future(_reply())

    try:
        from lark_oapi.ws import Client as WsClient

        handler = lark.EventDispatcherHandler.builder("", "").register_p2_im_message_receive_v1(on_message).build()
        ws = WsClient(app_id, app_secret, event_handler=handler, log_level=logging.INFO)
        ws.start()  # 阻塞
    except Exception:  # noqa: BLE001
        logger.exception("飞书渠道启动失败")
