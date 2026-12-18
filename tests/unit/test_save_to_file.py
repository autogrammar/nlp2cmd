"""Saving the results of a browser run to a file and to the clipboard (PLF-145, PLF-164)."""

import os
import time
from types import SimpleNamespace

import pytest

from nlp2cmd.pipeline_runner_browser_multi_persist import BrowserMultiPersistMixin
from nlp2cmd.utils.yaml_compat import yaml


@pytest.fixture
def save(tmp_path):
    def run(records, **spec):
        printed = []
        console = SimpleNamespace(print=lambda text, language: printed.append((language, text)))
        state = SimpleNamespace(extracted_data=records, console_wrapper=console)
        target = tmp_path / "out" / "data.txt"
        outcome = BrowserMultiPersistMixin()._legacy_multi_save_to_file(
            state, {"filename": str(target), **spec}, 3
        )
        return SimpleNamespace(
            outcome=outcome,
            lines=target.read_text().splitlines() if target.is_file() else None,
            texts=[text for language, text in printed if language == "text"],
            reports=[yaml.safe_load(text) for language, text in printed if language == "yaml"],
            target=target,
        )

    return run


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


COPY = 'echo "$(basename "$0") $*" > "$COPIED"; cat >> "$COPIED"'


@pytest.mark.parametrize(
    ("records", "lines"),
    [
        (["a", " A ", "", "b"], ["a", "b"]),
        ([{"url": "https://a.pl"}, {"oferteo_url": "https://o.pl/1"}], ["https://a.pl", "https://o.pl/1"]),
        ([{"name": "Firma", "city": "Gdańsk"}], ["Firma Gdańsk"]),
        (
            [{"website": "https://firma.pl", "url": "https://p.pl"}, {"website": ""}, {"url": "https://q.pl"}],
            ["https://firma.pl"],
        ),
        ([{"website": "https://firma.pl"}, {"website": "https://facebook.com/x"}, "note"], ["https://firma.pl", "note"]),
        (
            [{"website": "", "oferteo_url": "https://o.pl/1", "url": "https://p.pl"}, {"website": None, "url": "https://p.pl"}],
            ["https://o.pl/1", "https://p.pl"],
        ),
    ],
)
def test_the_lines_of_the_file(save, records, lines):
    result = save(records)
    assert (result.outcome, result.lines) == (None, lines)
    assert result.reports == [
        {"status": "saved_to_file", "filename": str(result.target), "entries": len(lines)}
    ]


def test_nothing_to_save(save):
    result = save([])
    assert (result.outcome, result.lines) == ("continue", None)
    assert "No data to save" in result.texts[0]


def test_a_failed_write_is_reported(save, tmp_path):
    (tmp_path / "file").write_text("")
    result = save(["a"], filename=str(tmp_path / "file" / "data.txt"))
    assert not result.outcome.success
    assert result.outcome.error.startswith("Action 3: Save to file failed: ")


@pytest.mark.parametrize("option", ["also_print", "print_to_terminal"])
def test_the_lines_are_printed(save, option):
    assert save(["a", "b"], **{option: True}).texts[1] == "a\nb"


@pytest.mark.parametrize("option", ["also_copy", "copy_to_clipboard"])
@pytest.mark.parametrize(
    ("scripts", "command"),
    [
        ({"wl_copy": COPY, "xclip": COPY}, "wl-copy "),
        ({"wl_copy": "echo no display >&2; exit 1", "xclip": COPY}, "xclip -selection clipboard"),
        ({"xsel": COPY}, "xsel --clipboard --input"),
    ],
)
def test_the_first_working_program_copies_the_lines(save, tools, option, scripts, command):
    copied = tools(**scripts)
    result = save(["a", "ż"], **{option: True})
    assert copied.read_text() == f"{command}\na\nż\n"
    assert result.reports[0] == {"status": "copied_to_clipboard", "lines": 2}
    assert result.reports[1]["status"] == "saved_to_file"


@pytest.mark.parametrize(
    ("scripts", "error"), [({}, ""), ({"xclip": "echo no display >&2; exit 1"}, "no display\n")]
)
def test_a_failed_copy_does_not_stop_the_save(save, tools, scripts, error):
    tools(**scripts)
    result = save(["a"], also_copy=True)
    assert result.reports[0] == {
        "status": "clipboard_copy_skipped",
        "reason": "no_clipboard_tool",
        "error": error,
    }
    assert (result.outcome, result.lines) == (None, ["a"])


def test_a_program_that_stays_in_the_background_is_not_waited_for(save, tools):
    """xclip serves the clipboard in the background and keeps its error stream open."""
    copied = tools(xclip=COPY + "\nsleep 5 &")
    start = time.monotonic()
    result = save(["a"], also_copy=True)
    assert time.monotonic() - start < 2
    assert copied.read_text().endswith("a\n")
    assert result.reports[0] == {"status": "copied_to_clipboard", "lines": 1}
