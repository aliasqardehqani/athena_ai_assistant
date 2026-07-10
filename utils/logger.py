"""
Logging setup.

Every event in the bot (message received, file saved, forwarded to memory,
error) must be logged both to console and to logs/app.log, so we configure
the root logger once at startup and every module just does:

    logger = logging.getLogger(__name__)

This keeps logging configuration in one place instead of duplicated
basicConfig() calls scattered across handlers.
"""

from __future__ import annotations

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logging(log_level: str, logs_directory: Path) -> None:
    """Configure root logger with console + rotating file handlers."""
    logs_directory.mkdir(parents=True, exist_ok=True)
    log_file = logs_directory / "app.log"

    formatter = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    console_handler = logging.StreamHandler(stream=sys.stdout)
    console_handler.setFormatter(formatter)

    file_handler = RotatingFileHandler(
        filename=log_file,
        maxBytes=5 * 1024 * 1024,  # 5 MB per file
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(log_level.upper())
    root_logger.handlers.clear()
    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

    # python-telegram-bot's internal HTTP library is noisy at INFO/DEBUG.
    logging.getLogger("httpx").setLevel(logging.WARNING)