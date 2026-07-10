"""
Abstraction layer for the assistant's "memory" storage.

Phase 1 uses a Telegram group as a stand-in memory store. This interface
is what lets us swap that out later (SQLiteMemoryBackend, VectorMemoryBackend,
etc.) without touching a single handler. Handlers only ever depend on
MemoryBackend, never on TelegramMemoryBackend directly.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from telegram import Message


class MemoryBackend(ABC):
    """Defines how incoming events get persisted into the assistant's memory."""

    @abstractmethod
    async def remember_message(self, message: Message) -> None:
        """
        Persist an already-received Telegram message (text, voice, document,
        photo, video, audio, ...) into memory.

        Phase 1 implementation forwards the message into a storage group.
        Future implementations might extract embeddings, store structured
        rows in a database, etc. — the handler calling this doesn't need
        to know or care.
        """
        raise NotImplementedError