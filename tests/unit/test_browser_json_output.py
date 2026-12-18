"""A .json output file contains valid JSON (PLF-148)."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

from nlp2cmd.dom_actions.save import SaveToFileAction
from nlp2cmd.pipeline_runner_browser_multi_persist import BrowserMultiPersistMixin

RECORDS = [
    {"name": "Zażółć", "url": "https://firma.pl/a"},
    {"name": "Druga", "url": "https://firma.pl/b"},
]


def _save_with_dom_action(target):
    printed = []
    console = SimpleNamespace(print=lambda text, **k: printed.append(text))
    ctx = SimpleNamespace(action_spec={"filename": str(target)}, extracted_data=RECORDS, console=console)
    result = SaveToFileAction().execute(ctx)
    assert result.success, result.error
    assert result.data["entries"] == 2
    return printed


def _save_with_legacy_runner(target):
    printed = []
    console = SimpleNamespace(print=lambda text, **k: printed.append(text))
    state = SimpleNamespace(extracted_data=RECORDS, console_wrapper=console, console=console)
    outcome = BrowserMultiPersistMixin()._legacy_multi_save_to_file(state, {"filename": str(target)}, 0)
    assert getattr(outcome, "success", True)
    return printed


SAVERS = pytest.mark.parametrize("save", [_save_with_dom_action, _save_with_legacy_runner])


@SAVERS
@pytest.mark.parametrize("name", ["firmy.json", "firmy.JSON"])
def test_json_file_holds_the_full_records(tmp_path, save, name):
    target = tmp_path / name
    printed = save(target)
    assert json.loads(target.read_text(encoding="utf-8")) == RECORDS
    assert "Zażółć" in target.read_text(encoding="utf-8")
    assert any("Saved 2 entries" in line for line in printed)


@SAVERS
def test_text_file_keeps_one_line_per_entry(tmp_path, save):
    target = tmp_path / "firmy.txt"
    save(target)
    assert target.read_text(encoding="utf-8") == "https://firma.pl/a\nhttps://firma.pl/b\n"
