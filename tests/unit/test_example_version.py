"""PLF-146. Example metadata must track nlp2cmd without executing demos."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from unittest.mock import patch

import pytest
import tomllib

import nlp2cmd

ROOT = Path(__file__).resolve().parents[2]
INIT = ROOT / "examples/04_domain_specific/__init__.py"


def load_examples(monkeypatch):
    name = "_nlp2cmd_domain_examples"
    spec = importlib.util.spec_from_file_location(name, INIT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, name, module)
    spec.loader.exec_module(module)
    assert not any(key.startswith(name + ".") for key in sys.modules)
    return module


def test_examples_match_the_project_without_loading_demos(monkeypatch):
    module = load_examples(monkeypatch)
    with (ROOT / "pyproject.toml").open("rb") as stream:
        version = tomllib.load(stream)["project"]["version"]
    assert module.__version__ == nlp2cmd.__version__ == version
    assert "devops" in module.__all__
    assert "shell_validation" not in module.__all__
    assert len(module.__all__) == len(set(module.__all__))
    assert all(name.isidentifier() and not name.startswith("_") for name in module.__all__)


def test_examples_use_the_active_package_version(monkeypatch):
    monkeypatch.setattr(nlp2cmd, "__version__", "9.8.7.dev1")
    assert load_examples(monkeypatch).__version__ == "9.8.7.dev1"


def test_domain_names_are_lazy_and_unknown_modules_are_not_advertised(monkeypatch, tmp_path):
    # Exercise a real namespace import without needing to ship or run any demos.
    domain = tmp_path / "devops"
    domain.mkdir()
    (domain / "demo.py").write_text("raise AssertionError('demo ran')\n", encoding="utf-8")
    with patch.dict(sys.modules):
        module = load_examples(monkeypatch)
        monkeypatch.setattr(module, "__path__", [str(tmp_path)])
        assert module.devops.__name__ == module.__name__ + ".devops"
        assert list(module.devops.__path__) == [str(domain)]
        assert not any(key.startswith(module.devops.__name__ + ".") for key in sys.modules)
        with pytest.raises(AttributeError):
            _ = module.shell_validation
