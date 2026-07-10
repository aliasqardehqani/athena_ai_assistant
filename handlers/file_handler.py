"""
Handles generic files: documents, photos, videos, and audio.
(ZIP/PDF arrive as "document" — Telegram doesn't distinguish them at the
API level, so we store by mime_type/extension rather than special-casing.)
"""

from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import ContextTypes

from models.events import FileMeta

logger = logging.getLogger(__name__)


async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    user = update.effective_user
    if message is None or user is None:
        return

    deps = context.bot_data["deps"]
    settings = deps.settings

    kind: str | None = None
    file_id: str | None = None
    file_unique_id: str | None = None
    file_name: str | None = None
    mime_type: str | None = None

    if message.document:
        kind = "document"
        file_id = message.document.file_id
        file_unique_id = message.document.file_unique_id
        file_name = message.document.file_name
        mime_type = message.document.mime_type
    elif message.photo:
        kind = "photo"
        largest = message.photo[-1]
        file_id = largest.file_id
        file_unique_id = largest.file_unique_id
        file_name = "photo.jpg"
        mime_type = "image/jpeg"
    elif message.video:
        kind = "video"
        file_id = message.video.file_id
        file_unique_id = message.video.file_unique_id
        file_name = message.video.file_name or "video.mp4"
        mime_type = message.video.mime_type
    elif message.audio:
        kind = "audio"
        file_id = message.audio.file_id
        file_unique_id = message.audio.file_unique_id
        file_name = message.audio.file_name or "audio.mp3"
        mime_type = message.audio.mime_type

    if kind is None or file_id is None or file_unique_id is None:
        return

    try:
        telegram_file = await context.bot.get_file(file_id)
        saved_path = await deps.file_storage_service.save_generic_file(
            telegram_file=telegram_file,
            when=message.date,
            files_root=settings.files_directory,
            original_name=file_name,
            kind=kind,
        )

        meta = FileMeta(
            user_id=user.id,
            username=user.username,
            chat_id=message.chat_id,
            message_id=message.message_id,
            date=message.date,
            file_id=file_id,
            file_unique_id=file_unique_id,
            file_name=file_name,
            mime_type=mime_type,
            saved_path=saved_path,
            kind=kind,
        )
        logger.info("Received file: %s", meta)

        await deps.memory_backend.remember_message(message)

    except Exception:
        logger.exception("Failed to handle file message_id=%s", message.message_id)