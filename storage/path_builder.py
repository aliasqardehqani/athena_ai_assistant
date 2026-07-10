"""
Builds organized, date-partitioned storage paths.

Isolating this logic means the year/month folder scheme (data/voices/2026/07/...)
lives in exactly one place. If the partitioning strategy ever changes
(e.g. by user_id instead of by date), only this class needs to change.
"""

from __future__ import annotations

from datetime import datetime
from pathlib import Path


class PathBuilder:
    """Resolves and creates date-partitioned directories under a root."""

    def __init__(self, root_directory: Path) -> None:
        self._root_directory = root_directory

    def build_dated_directory(self, category_root: Path, when: datetime) -> Path:
        """
        Return category_root/YYYY/MM, creating it if needed.

        category_root is expected to already be an absolute-ish path such
        as settings.voices_directory.
        """
        target_dir = category_root / f"{when.year:04d}" / f"{when.month:02d}"
        target_dir.mkdir(parents=True, exist_ok=True)
        return target_dir

    @staticmethod
    def safe_filename(file_unique_id: str, suggested_name: str) -> str:
        """
        Prefix filenames with the Telegram file_unique_id to guarantee
        uniqueness even if two files share the same original name.
        """
        cleaned = suggested_name.replace("/", "_").replace("\\", "_")
        return f"{file_unique_id}_{cleaned}"