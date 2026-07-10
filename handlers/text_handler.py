"""
Handles plain text messages: saves them as-is and forwards to memory.
No AI processing happens here in Phase 1 — that's intentional.
"""

from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import ContextTypes

from models.events import TextMeta

logger = logging.getLogger(__name__)


async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    user = update.effective_user
    if message is None or user is None or message.text is None:
        return

    deps = context.bot_data["deps"]
    settings = deps.settings

    try:
        saved_path = deps.file_storage_service.save_text(
            text=message.text,
            when=message.date,
            texts_root=settings.texts_directory,
            message_id=message.message_id,
        )

        meta = TextMeta(
            user_id=user.id,
            username=user.username,
            chat_id=message.chat_id,
            message_id=message.message_id,
            date=message.date,
            text=message.text,
        )
        logger.info("Received text message: %s", meta)

        await deps.memory_backend.remember_message(message)
        _ = saved_path  # kept for future indexing use

    except Exception:
        logger.exception("Failed to handle text message_id=%s", message.message_id)