"""
Handles voice messages: downloads and saves them (no transcription yet),
records metadata, and forwards them into the memory group.
"""

from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import ContextTypes

from models.events import VoiceMeta

logger = logging.getLogger(__name__)


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    user = update.effective_user
    if message is None or user is None or message.voice is None:
        return

    deps = context.bot_data["deps"]
    settings = deps.settings
    voice = message.voice

    try:
        telegram_file = await voice.get_file()
        saved_path = await deps.file_storage_service.save_voice(
            telegram_file=telegram_file,
            when=message.date,
            voices_root=settings.voices_directory,
        )

        meta = VoiceMeta(
            user_id=user.id,
            username=user.username,
            chat_id=message.chat_id,
            message_id=message.message_id,
            date=message.date,
            file_id=voice.file_id,
            file_unique_id=voice.file_unique_id,
            duration=voice.duration,
            saved_path=saved_path,
        )
        logger.info("Received voice message: %s", meta)

        await deps.memory_backend.remember_message(message)

    except Exception:
        logger.exception("Failed to handle voice message_id=%s", message.message_id)