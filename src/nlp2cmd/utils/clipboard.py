"""Copy text to the system clipboard."""

from __future__ import annotations

import subprocess
import tempfile

_COPY_COMMANDS = (
    ("wl-copy",),  # Wayland
    ("xclip", "-selection", "clipboard"),
    ("xsel", "--clipboard", "--input"),
)


def copy_to_clipboard(text: str, timeout: float = 3) -> tuple[bool, str]:
    """Copy the text with the first program that works.

    Returns whether the text was copied and the last error message. The message
    is empty when no program is installed.
    """
    error = ""
    for command in _COPY_COMMANDS:
        # These programs stay in the background to serve the clipboard and keep
        # their error stream open. Reading it from a pipe would wait for them.
        with tempfile.TemporaryFile() as errors:
            try:
                done = subprocess.run(
                    command,
                    input=text.encode("utf-8"),
                    stdout=subprocess.DEVNULL,
                    stderr=errors,
                    timeout=timeout,
                )
            except FileNotFoundError:
                continue
            except (OSError, subprocess.SubprocessError) as e:
                error = str(e)
                continue
            if done.returncode == 0:
                return True, ""
            errors.seek(0)
            error = errors.read().decode("utf-8", errors="ignore")
    return False, error
