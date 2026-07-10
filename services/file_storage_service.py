"""
Handles downloading Telegram files to disk and producing metadata objects.

This service is the single place that knows how to talk to python-telegram-bot's
File API and write bytes to disk. Handlers stay thin and only orchestrate
(receive event -> call service -> forward to memory -> log), which keeps
each handler easy to read and easy to test in isolation.
"""

from __future__ import annotations

import logging
from datetime import datetime
from pathlib import Path

from telegram import File

from storage.path_builder import PathBuilder

logger = logging.getLogger(__name__)


class FileStorageService:
    """Downloads Telegram File objects into organized local directories."""

    def __init__(self, path_builder: PathBuilder) -> None:
        self._path_builder = path_builder

    async def save_voice(
        self,
        telegram_file: File,
        when: datetime,
        voices_root: Path,
    ) -> Path:
        target_dir = self._path_builder.build_dated_directory(voices_root, when)
        filename = self._path_builder.safe_filename(
            telegram_file.file_unique_id, "voice.ogg"
        )
        destination = target_dir / filename
        await telegram_file.download_to_drive(custom_path=destination)
        logger.info("Voice file saved to %s", destination)
        return destination

    async def save_generic_file(
        self,
        telegram_file: File,
        when: datetime,
        files_root: Path,
        original_name: str | None,
        kind: str,
    ) -> Path:
        target_dir = self._path_builder.build_dated_directory(files_root, when)
        suggested_name = original_name or f"{kind}.bin"
        filename = self._path_builder.safe_filename(
            telegram_file.file_unique_id, suggested_name
        )
        destination = target_dir / filename
        await telegram_file.download_to_drive(custom_path=destination)
        logger.info("File (%s) saved to %s", kind, destination)
        return destination

    def save_text(
        self,
        text: str,
        when: datetime,
        texts_root: Path,
        message_id: int,
    ) -> Path:
        target_dir = self._path_builder.build_dated_directory(texts_root, when)
        destination = target_dir / f"{message_id}.txt"
        destination.write_text(text, encoding="utf-8")
        logger.info("Text message saved to %s", destination)
        return destination