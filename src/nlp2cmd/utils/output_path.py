"""Output file paths named in natural-language prompts."""

from __future__ import annotations

from pathlib import Path


def prepare_output_path(filename: str) -> Path:
    """Expand the home directory and create the missing parent directories.

    The data may come from a long extraction, so a missing directory must not
    make the save step fail.
    """
    path = Path(filename).expanduser()
    path.parent.mkdir(parents=True, exist_ok=True)
    return path
