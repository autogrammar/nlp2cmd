"""Every copy to the clipboard uses the shared function (PLF-165)."""

import os
import time
from types import SimpleNamespace

import pytest

from nlp2cmd.automation.step_validator import StepValidator
from nlp2cmd.dom_actions.save import SaveToFileAction

COPY = 'echo "$(basename "$0")" > "$COPIED"; cat >> "$COPIED"'
FAIL = "echo no display >&2; exit 1"


@pytest.fixture
def tools(tmp_path, monkeypatch):
    """Replace the clipboard programs; a program without a script is not installed."""
    folder = tmp_path / "bin"
    folder.mkdir()
    monkeypatch.setenv("PATH", str(folder))
    monkeypatch.setenv("COPIED", str(tmp_path / "copied"))

    def install(**scripts):
        for name, script in scripts.items():
            path = folder / name.replace("_", "-")
            path.write_text(f"#!/bin/sh\nPATH={os.defpath}\n{script}\n")
            path.chmod(0o755)
        return tmp_path / "copied"

    return install


def _save(tmp_path):
    """Save two lines with the DOM action; return whether it reported a copy."""
    printed = []
    ctx = SimpleNamespace(
        action_spec={"filename": str(tmp_path / "data.txt"), "also_copy": True},
        extracted_data=["a", "ż"],
        console=SimpleNamespace(print=lambda text, language: printed.append(text)),
    )
    assert SaveToFileAction().execute(ctx).success
    return "📋 Copied 2 lines to clipboard" in printed


@pytest.fixture(params=["dom_action", "step_validator"])
def copy(request, tmp_path):
    if request.param == "dom_action":
        return lambda: _save(tmp_path)
    return lambda: StepValidator.set_clipboard("a\nż\n")


@pytest.mark.parametrize(
    ("scripts", "program"),
    [({"wl_copy": COPY, "xclip": COPY}, "wl-copy"), ({"wl_copy": FAIL, "xclip": COPY}, "xclip"), ({"xsel": COPY}, "xsel")],
)
def test_the_first_working_program_copies_the_text(copy, tools, scripts, program):
    copied = tools(**scripts)
    assert copy() is True
    assert copied.read_text() == f"{program}\na\nż\n"


@pytest.mark.parametrize("scripts", [{}, {"wl_copy": FAIL, "xclip": FAIL, "xsel": FAIL}])
def test_a_failed_copy_is_not_reported_as_copied(copy, tools, scripts):
    tools(**scripts)
    assert copy() is False


def test_a_program_that_stays_in_the_background_is_not_waited_for(copy, tools):
    tools(xclip=COPY + "\nsleep 5 &")
    start = time.monotonic()
    assert copy() is True
    assert time.monotonic() - start < 1.5
