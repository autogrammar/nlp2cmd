"""Regression coverage for console version provenance."""

import os
from zipfile import ZipFile

import pytest
from click.testing import CliRunner

from nlp2cmd import version_probe


@pytest.fixture
def checkout(tmp_path):
    (tmp_path / "pyproject.toml").write_text('[project]\nname="nlp2cmd"\nversion="1.2.3"\n')
    for package in ("nlp2cmd", "app2schema"):
        path = tmp_path / "src" / package / "__init__.py"
        path.parent.mkdir(parents=True)
        path.write_text(f"NAME = {package!r}\n")
    (tmp_path / "dist").mkdir()
    return tmp_path


def write_wheel(root, name, *, changed=False, omit=None):
    path = root / "dist" / name
    with ZipFile(path, "w") as archive:
        for module in (root / "src").rglob("*.py"):
            member = module.relative_to(root / "src").as_posix()
            if member == omit:
                continue
            content = module.read_bytes()
            if changed and member.startswith("app2schema/"):
                content = content.replace(b"NAME", b"TYPE")
            archive.writestr(member, content)
    return path


def test_probe_selects_latest_wheel_and_compares_bytes(checkout, monkeypatch):
    edit = {"version": "1.2.3", "editable": True}
    monkeypatch.setattr(version_probe, "_installed_facts", lambda: edit)
    old = write_wheel(checkout, "nlp2cmd-1.2.2-py3-none-any.whl", changed=True)
    os.utime(old, (10, 10))
    wheel = write_wheel(checkout, "nlp2cmd-1.2.3-py3-none-any.whl")
    os.utime(wheel, (20, 20))

    result = version_probe.probe(checkout)
    assert result["source"] == {"version": "1.2.3", "head": None}
    assert result["installed"] == edit
    assert result["built"]["name"] == wheel.name
    assert result["built"]["size"] == wheel.stat().st_size
    assert result["built"]["mtime"].startswith("1970-01-01")
    assert result["built"]["parity"] == "match"

    write_wheel(checkout, wheel.name, changed=True)
    assert version_probe.probe(checkout)["built"]["parity"] == "build_content_differs"

    write_wheel(checkout, wheel.name, omit="app2schema/__init__.py")
    assert version_probe.probe(checkout)["built"]["parity"] == "build_file_mismatch"


def test_probe_does_not_infer_source_from_an_install(tmp_path, monkeypatch):
    installed = {"version": "1.2.3", "editable": False}
    monkeypatch.setattr(version_probe, "_installed_facts", lambda: installed)
    assert version_probe.probe(tmp_path) == {
        "source": None,
        "installed": installed,
        "built": None,
    }


def test_argparse_versions_exit_before_running_tools(monkeypatch, capsys):
    from nlp2cmd.cli import setup_tools
    from nlp2cmd.mcp import server

    def unexpected_effect(*args, **kwargs):
        pytest.fail("The version flag executed a tool")

    monkeypatch.setattr(setup_tools.subprocess, "run", unexpected_effect)
    monkeypatch.setattr(server, "run_stdio", unexpected_effect)
    monkeypatch.setattr(version_probe, "version_report", lambda name: name + " provenance")
    for main, program in [
        (setup_tools.setup_main, "nlp2cmd-setup"),
        (setup_tools.desktop_main, "nlp2cmd-install-desktop"),
        (server.main, "nlp2cmd-mcp"),
    ]:
        with pytest.raises(SystemExit) as exc:
            main(["--version"])
        assert exc.value.code == 0
        assert capsys.readouterr().out == f"{program} provenance\n"


def test_click_version_exits_without_required_operands(monkeypatch):
    from app2schema.cli import main

    monkeypatch.setattr(version_probe, "version_report", lambda name: name + " provenance")
    result = CliRunner().invoke(main, ["--version"], prog_name="app2schema")
    assert result.exit_code == 0
    assert result.output == "app2schema provenance\n"


@pytest.mark.parametrize("flag", ["--version", "-v"])
def test_root_version_skips_autoupdate(monkeypatch, capsys, flag):
    import sys

    from nlp2cmd import autoupdate
    from nlp2cmd.cli.main import cli_entry_point

    def unexpected_update(*args, **kwargs):
        pytest.fail("The version flag invoked the updater")

    monkeypatch.setattr(autoupdate, "check_for_updates", unexpected_update)
    monkeypatch.setattr(version_probe, "version_report", lambda name: name + " provenance")
    monkeypatch.setattr(sys, "argv", ["nlp2cmd", flag])
    with pytest.raises(SystemExit) as exc:
        cli_entry_point()
    assert exc.value.code == 0
    assert capsys.readouterr().out == "nlp2cmd provenance\n"


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (["--version"], True),
        (["-v"], True),
        (["--dsl", "shell", "--version"], True),
        (["--dsl=shell", "-v"], True),
        (["--", "--version"], False),
        (["examples", "-v"], False),
        (["list files", "--version"], False),
        ([], False),
    ],
)
def test_root_version_detection(args, expected):
    from nlp2cmd.cli.main import _root_version_requested

    assert _root_version_requested(args) is expected
