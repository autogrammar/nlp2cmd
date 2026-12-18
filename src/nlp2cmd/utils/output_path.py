"""Output file paths named in natural-language prompts."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def prepare_output_path(filename: str) -> Path:
    """Expand the home directory and create the missing parent directories.

    The data may come from a long extraction, so a missing directory must not
    make the save step fail.
    """
    path = Path(filename).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def write_entries(filename: str, lines: list[str], records: list[Any]) -> tuple[Path, int]:
    """Write the records as JSON to a .json file, or one line per entry otherwise.

    Returns the written path and the number of entries in it.
    """
    path = prepare_output_path(filename)
    if path.suffix.lower() == ".json":
        content = json.dumps(records, ensure_ascii=False, indent=2, default=str)
        count = len(records)
    else:
        content = "\n".join(lines)
        count = len(lines)
    path.write_text(content + "\n", encoding="utf-8")
    return path, count
