"""
Wires up the Application: dependency construction and handler registration.

Dependencies (settings, services, memory backend) are constructed once here
and stashed in context.bot_data["deps"], giving handlers simple, explicit
access without global state or import-time singletons. Swapping the memory
backend later means changing exactly one line in _build_dependencies().
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from telegram import Update
from telegram.ext import (
    Application,
    ApplicationBuilder,
    ContextTypes,
    filters,
    MessageHandler,
)

from config.settings import Settings, get_settings
from handlers.error_handler import global_error_handler
from handlers.file_handler import handle_file
from handlers.text_handler import handle_text
from handlers.voice_handler import handle_voice
from memory.base import MemoryBackend
from memory.telegram_backend import TelegramMemoryBackend
from services.file_storage_service import FileStorageService
from storage.path_builder import PathBuilder

logger = logging.getLogger(__name__)



@dataclass(slots=True)
class Dependencies:
    """Container for objects handlers need, injected via bot_data."""

    settings: Settings
    file_storage_service: FileStorageService
    memory_backend: MemoryBackend
    
# async def debug_print_chat_id(update, context: ContextTypes.DEFAULT_TYPE) -> None:
#     """TEMPORARY: prints chat_id and chat type for any incoming message.
#     Remove this handler once MEMORY_GROUP_ID has been found."""
#     chat = update.effective_chat
#     if chat is not None:
#         logger.info(
#             "DEBUG chat_id=%s type=%s title=%s",
#             chat.id, chat.type, chat.title,
#         )

def _build_dependencies(settings: Settings) -> Dependencies:
    path_builder = PathBuilder(root_directory=settings.data_directory)
    file_storage_service = FileStorageService(path_builder=path_builder)

    # This is the one line to change when Phase 1's Telegram-group memory
    # is replaced by a real backend (SQLite, vector store, etc.).
    memory_backend: MemoryBackend = TelegramMemoryBackend(
        memory_group_id=settings.memory_group_id
    )

    return Dependencies(
        settings=settings,
        file_storage_service=file_storage_service,
        memory_backend=memory_backend,
    )


def build_application(settings: Settings | None = None) -> Application:
    """Construct and configure the Telegram Application (but don't run it)."""
    settings = settings or get_settings()

    application = (
        ApplicationBuilder()
        .token(settings.bot_token)
        .build()
    )

    application.bot_data["deps"] = _build_dependencies(settings)

    # application.add_handler(
    #     MessageHandler(filters.ALL, debug_print_chat_id),
    #     group=-1,
    # )
    
    application.add_handler(
        MessageHandler(filters.VOICE, handle_voice)
    )
    application.add_handler(
        MessageHandler(
            filters.Document.ALL | filters.PHOTO | filters.VIDEO | filters.AUDIO,
            handle_file,
        )
    )
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text)
    )

    application.add_error_handler(global_error_handler)

    logger.info("Application built and handlers registered")
    return application
