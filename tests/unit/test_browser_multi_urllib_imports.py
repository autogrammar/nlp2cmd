"""Regression tests for urllib imports broken by the browser multi-action mixin split (PLF-136)."""

import ast
import importlib.util
from pathlib import Path

import pytest

import nlp2cmd.pipeline_runner_browser_multi_extract as extract_module
from nlp2cmd.pipeline_runner_browser_multi_extract import BrowserMultiExtractMixin

SRC = Path(extract_module.__file__).parent
MIXIN_FILES = [
    "pipeline_runner_browser_multi_extract.py",
    "pipeline_runner_browser_multi_forms.py",
]


@pytest.mark.parametrize("name", MIXIN_FILES)
def test_every_absolute_import_in_mixin_resolves(name):
    tree = ast.parse((SRC / name).read_text(encoding="utf-8"))
    missing = sorted(
        node.module
        for node in ast.walk(tree)
        if isinstance(node, ast.ImportFrom)
        and node.level == 0
        and node.module
        and importlib.util.find_spec(node.module.split(".")[0]) is None
    )
    assert missing == []


def test_extract_companies_uses_module_level_urlparse():
    code = BrowserMultiExtractMixin._legacy_multi_extract_companies.__code__
    assert "urlparse" not in code.co_varnames
    assert extract_module.urlparse.__module__ == "urllib.parse"
