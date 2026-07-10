"""
Phase 1 memory backend: a private Telegram group used as temporary storage.

The bot must already be an administrator of MEMORY_GROUP_ID. Every
significant incoming message gets forwarded there, giving us a durable,
chronological, human-browsable memory log with zero database setup.
"""

from __future__ import annotations

import logging

from telegram import Message
from telegram.error import TelegramError

logger = logging.getLogger(__name__)

from memory.base import MemoryBackend


class TelegramMemoryBackend(MemoryBackend):
    """Forwards incoming messages into a designated Telegram group."""

    def __init__(self, memory_group_id: int) -> None:
        self._memory_group_id = memory_group_id

    async def remember_message(self, message: Message) -> None:
        try:
            await message.forward(chat_id=self._memory_group_id)
            logger.info(
                "Forwarded message_id=%s from chat_id=%s into memory group",
                message.message_id,
                message.chat_id,
            )
        except TelegramError:
            # Memory storage failing must never crash the bot or block
            # the user-facing response — we log and move on.
            logger.exception(
                "Failed to forward message_id=%s into memory group",
                message.message_id,
            )