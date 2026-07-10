"""
Entry point. Loads config, sets up logging, builds the application, and
runs it with long polling — a single always-on local process, no Docker,
no web server, as required for Phase 1.
"""

from __future__ import annotations

import logging

from bot.app import build_application
from config.settings import get_settings
from utils.logger import setup_logging

logger = logging.getLogger(__name__)


def main() -> None:
    settings = get_settings()
    setup_logging(log_level=settings.log_level, logs_directory=settings.logs_directory)

    logger.info("Starting AI Assistant Bot (Phase 1: Telegram gateway)")
    application = build_application(settings)

    application.run_polling(allowed_updates=["message"])


if __name__ == "__main__":
    main()