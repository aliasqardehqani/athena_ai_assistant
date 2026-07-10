"""Basic unit tests for PathBuilder — run with `pytest`."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from storage.path_builder import PathBuilder


def test_build_dated_directory_creates_year_month(tmp_path: Path) -> None:
    builder = PathBuilder(root_directory=tmp_path)
    when = datetime(2026, 7, 10)

    result = builder.build_dated_directory(tmp_path / "voices", when)

    assert result == tmp_path / "voices" / "2026" / "07"
    assert result.exists()


def test_safe_filename_prefixes_with_unique_id() -> None:
    filename = PathBuilder.safe_filename("abc123", "report.pdf")
    assert filename == "abc123_report.pdf"