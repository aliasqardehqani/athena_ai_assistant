"""
Data models for incoming Telegram events.

Using frozen dataclasses (immutable, hashable, cheap) rather than dicts
keeps handler code typed and self-documenting, and makes it trivial to
swap in pydantic models later if validation needs grow (e.g. once a real
Memory subsystem is built).
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


@dataclass(frozen=True, slots=True)
class BaseEventMeta:
    """Common metadata present on every incoming Telegram event."""

    user_id: int
    username: str | None
    chat_id: int
    message_id: int
    date: datetime


@dataclass(frozen=True, slots=True)
class VoiceMeta(BaseEventMeta):
    """Metadata for a received voice message."""

    file_id: str
    file_unique_id: str
    duration: int
    saved_path: Path


@dataclass(frozen=True, slots=True)
class TextMeta(BaseEventMeta):
    """Metadata for a received text message."""

    text: str


@dataclass(frozen=True, slots=True)
class FileMeta(BaseEventMeta):
    """Metadata for a received generic file (document/photo/video/audio)."""

    file_id: str
    file_unique_id: str
    file_name: str | None
    mime_type: str | None
    saved_path: Path
    kind: str  # "document" | "photo" | "video" | "audio"