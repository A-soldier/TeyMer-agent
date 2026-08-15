"""Telegram 渠道（长轮询，简化版）。

依赖 python-telegram-bot（可选）：``pip install -e ".[telegram]"``。
需在 config.yaml 中启用 ``channels.telegram`` 并设置 ``TELEGRAM_BOT_TOKEN``。
"""

from __future__ import annotations

import logging

from teymer.client import TeyMerClient

logger = logging.getLogger(__name__)

_ALLOWED_COMMANDS = {"/new", "/status", "/models", "/memory", "/help"}


async def _handle_text(client: TeyMerClient, text: str, chat_id: int) -> str:
    user_id = str(chat_id)
    thread_id = f"tg-{user_id}"
    if text.startswith("/new"):
        return "已开启新会话（发送消息即可开始）。"
    if text.startswith("/models"):
        names = [m["name"] for m in client.list_models()["models"]]
        return "可用模型：\n" + "\n".join(f"- {n}" for n in names)
    if text.startswith("/memory"):
        from teymer.memory.manager import get_memory_manager

        facts = get_memory_manager().list_facts(user_id)
        return "记忆：\n" + ("\n".join(f"- {f}" for f in facts) if facts else "（暂无）")
    if text.startswith("/help"):
        return "命令：/new 新会话、/models 模型、/memory 记忆、/help 帮助"
    return await client.achat(text, thread_id=thread_id, user_id=user_id)


async def start_telegram_channel(bot_token: str, allowed_users: list[str] | None = None) -> None:
    """启动 Telegram 长轮询（阻塞）。"""
    try:
        from telegram import Update
        from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
    except ImportError:
        logger.error("缺少 python-telegram-bot，请先 pip install -e '.[telegram]'")
        return

    client = TeyMerClient()

    async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
        user_id = str(update.effective_user.id)
        if allowed_users and user_id not in allowed_users:
            await update.message.reply_text("无权使用本机器人")
            return
        text = update.message.text or ""
        try:
            reply = await _handle_text(client, text, update.effective_user.id)
        except Exception:  # noqa: BLE001
            logger.exception("Telegram 处理失败")
            reply = "处理失败，请稍后再试"
        await update.message.reply_text(reply[:4000])

    application = Application.builder().token(bot_token).build()
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))
    application.add_handler(CommandHandler("new", on_message))
    application.add_handler(CommandHandler("status", on_message))
    application.add_handler(CommandHandler("models", on_message))
    application.add_handler(CommandHandler("memory", on_message))
    application.add_handler(CommandHandler("help", on_message))
    await application.run_polling()
