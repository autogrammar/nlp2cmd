"""Confirming and running a command (PLF-145, PLF-169, PLF-170)."""

import resource
import sys
import time
from types import SimpleNamespace

import pytest

from nlp2cmd.cli import helpers
from nlp2cmd.execution.runner import ExecutionResult, ExecutionRunner


class FakeConsole:
    """Console that answers the questions with the given texts."""

    def __init__(self, *answers):
        self.answers, self.printed = list(answers), []

    def input(self, prompt=""):
        return self.answers.pop(0)

    def print(self, *args, **kwargs):
        self.printed += [str(arg) for arg in args]


@pytest.fixture
def runner():
    def create(*answers, plain=True, **options):
        created = ExecutionRunner(console=FakeConsole(*answers), plain_output=plain, **options)
        created._cmd_history = None
        return created

    return create


# Streamed and collected output, as plain text and as Markdown blocks
MODES = [(stream, plain) for stream in (True, False) for plain in (True, False)]


@pytest.mark.parametrize(("stream", "plain"), MODES)
@pytest.mark.parametrize(
    ("command", "code", "stdout", "stderr"),
    [
        ("echo a; echo b", 0, "a\nb\n", ""),
        ("printf 'no newline'", 0, "no newline", ""),
        ("echo a; echo problem >&2; exit 3", 3, "a\n", "problem\n"),
        ("true", 0, "", ""),
        ("nonexistent_command_x 2>/dev/null", 127, "", ""),
    ],
)
def test_the_result(runner, capfd, command, code, stdout, stderr, stream, plain):
    created = runner(plain=plain)
    result = created.run_command(command, stream_output=stream)
    assert (result.exit_code, result.stdout, result.stderr) == (code, stdout, stderr)
    assert (result.success, result.command) == (code == 0, command)
    assert result.error_context == (None if code == 0 else stderr)
    assert created.execution_history == [result]
    if plain:
        assert tuple(capfd.readouterr()) == (stdout, stderr)
    else:
        text = "\n".join(created.console.printed)
        assert f"$ {command}" in text
        assert all(line in text for line in (stdout + stderr).split())
        assert ("✓ Command completed in" if code == 0 else f"✗ Command failed with exit code {code}") in text


@pytest.mark.parametrize("stream", [True, False])
def test_the_folder_and_the_environment(runner, tmp_path, stream):
    result = runner().run_command('pwd; echo "$VALUE"', cwd=tmp_path, env={"VALUE": "x"}, stream_output=stream)
    assert result.stdout == f"{tmp_path}\nx\n"


def test_much_output_on_both_streams(runner, capfd):
    script = "import sys; [(print('o' * 99), print('e' * 99, file=sys.stderr)) for _ in range(3000)]"
    result = runner().run_command(f'{sys.executable} -c "{script}"', timeout=30)
    assert (len(result.stdout), len(result.stderr)) == (300_000, 300_000)


@pytest.mark.parametrize("plain", [True, False])
def test_a_command_that_cannot_start(runner, tmp_path, plain):
    result = runner(plain=plain).run_command("true", cwd=tmp_path / "missing")
    assert (result.success, result.exit_code) == (False, -1)
    assert "missing" in result.error_context


def test_a_command_is_recorded_in_the_history(runner):
    created, calls = runner(), []
    created._cmd_history = SimpleNamespace(record=lambda **values: calls.append(values))
    created.run_command("exit 2")
    assert [(c["command"], c["success"], c["exit_code"]) for c in calls] == [("exit 2", False, 2)]


@pytest.mark.parametrize(("stream", "plain"), MODES)
def test_the_timeout_stops_the_command(runner, stream, plain):
    start = time.monotonic()
    result = runner(plain=plain).run_command("exec sleep 5", timeout=0.3, stream_output=stream)
    assert time.monotonic() - start < 2
    assert (result.success, result.exit_code, result.error_context) == (False, -1, "Timeout")


def test_the_timeout_also_counts_while_there_is_output(runner, capfd):
    start = time.monotonic()
    result = runner().run_command("exec yes", timeout=0.3)
    assert time.monotonic() - start < 3
    assert result.error_context == "Timeout"


def test_lines_are_shown_when_they_arrive(runner, monkeypatch):
    start, shown = time.monotonic(), {}
    write = lambda text: shown.setdefault(text.strip(), time.monotonic() - start)
    monkeypatch.setattr(sys, "stdout", SimpleNamespace(write=write, flush=lambda: None))
    runner().run_command(r"printf 'a\nb\nc\n'; sleep 1.5; echo d")
    assert max(shown["a"], shown["b"], shown["c"]) < 1 < shown["d"]


def test_waiting_does_not_use_the_processor(runner):
    used = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_utime
    before = used()
    assert runner().run_command("exec >&- 2>&-; sleep 1; exit 4").exit_code == 4
    assert used() - before < 0.3


@pytest.mark.parametrize("stream", [True, False])
def test_output_that_is_not_utf8(runner, stream):
    result = runner().run_command(r"printf 'a\377b\n'", stream_output=stream)
    assert (result.success, result.stdout) == (True, "a\ufffdb\n")


@pytest.mark.parametrize(
    ("answers", "ran"),
    [
        (["y"], "echo original"),
        (["e", "echo edited", "y"], "echo edited"),
        (["e", "echo first", "e", "echo second", "y"], "echo second"),
        (["e", "echo edited", "n"], None),
        (["e", ""], None),
        (["n"], None),
    ],
)
def test_the_confirmed_command_is_executed(runner, answers, ran):
    created, commands = runner(*answers, max_retries=0), []
    created.run_command = lambda command: commands.append(command) or ExecutionResult(True, command)
    result = created.run_with_recovery("echo original", "", use_resource_discovery=False)
    assert commands == ([ran] if ran else [])
    assert result.error_context == (None if ran else "User cancelled")


def test_an_edited_installation_command_is_executed(runner):
    created, commands = runner("e", "pip download playwright", "y", "y"), []
    created.run_command = lambda command, **options: commands.append(command) or ExecutionResult(True, command)
    helpers.console, original = FakeConsole("y"), helpers.console
    try:
        assert helpers._maybe_install_playwright("playwright not available", created, auto_install=False)
    finally:
        helpers.console = original
    assert commands[0] == "pip download playwright"
    assert commands[1].endswith("-m playwright install chromium")
