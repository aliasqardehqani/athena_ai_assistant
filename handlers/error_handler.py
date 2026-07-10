"""
Global error handler: ensures one bad update never crashes the whole bot.
python-telegram-bot routes any exception raised in a handler here.
"""

from __future__ import annotations

import logging

from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def global_error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error(
        "Unhandled exception while processing update=%s",
        update if isinstance(update, Update) else repr(update),
        exc_info=context.error,
    )