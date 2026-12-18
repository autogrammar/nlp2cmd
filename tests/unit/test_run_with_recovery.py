"""What happens after a command fails (PLF-145, PLF-171, PLF-172, PLF-173)."""

from types import SimpleNamespace

import pytest

import nlp2cmd.exploration.resource_discovery as resource_discovery
import nlp2cmd.generation.evolutionary_cache as evolutionary_cache
import nlp2cmd.llm.repair as llm_repair
import nlp2cmd.llm.validator as llm_validator
from nlp2cmd.execution.runner import ExecutionResult, ExecutionRunner, _NEEDS_CONSENT, _only_reads


class FakeConsole:
    def __init__(self, *answers):
        self.answers, self.questions, self.printed = list(answers), [], []

    def input(self, prompt=""):
        self.questions.append(prompt)
        return self.answers.pop(0)

    def print(self, *args, **kwargs):
        self.printed += [str(arg) for arg in args]


@pytest.fixture
def session(monkeypatch):
    """A runner whose commands, models and cache are replaced."""
    state = SimpleNamespace(
        ran=[], cached=[], results={}, verdicts={}, repairs={}, discovered=None, suggestion=None
    )

    def run_command(command):
        state.ran.append(command)
        code, stdout, stderr = state.results.get(command, (0, "ok", ""))
        return ExecutionResult(code == 0, command, code, stdout, stderr)

    def validate(query, command, output):
        passed = state.verdicts.get(command)
        return SimpleNamespace(
            skipped=passed is None, passed=passed, verdict="", score=0.5, reason="", model=""
        )

    def repair(command, **_):
        improved = state.repairs.get(command)
        return SimpleNamespace(
            success=improved is not None, improved_command=improved, reason="", patches_applied=[], model=""
        )

    class Cache:
        def __init__(self, **_):
            self.entries, self.fuzzy_index = {}, {}

        def save(self):
            state.cached += [entry["command"] for entry in self.entries.values()]

    discovery = SimpleNamespace(
        handle_execution_failure=lambda command, error, count: (bool(state.discovered), state.discovered)
    )
    monkeypatch.setattr(llm_validator, "LLMValidator", lambda: SimpleNamespace(validate=validate))
    monkeypatch.setattr(
        llm_repair, "LLMRepair", lambda: SimpleNamespace(is_configured=bool(state.repairs), repair=repair)
    )
    monkeypatch.setattr(evolutionary_cache, "EvolutionaryCache", Cache)
    monkeypatch.setattr(resource_discovery, "get_resource_discovery_manager", lambda: discovery)

    def start(command, *answers, on_suggestion=None, **options):
        console = FakeConsole(*answers)
        runner = ExecutionRunner(console=console, plain_output=True, **{"max_retries": 1, **options})
        runner.run_command = run_command
        if state.suggestion:
            runner.get_recovery_suggestion = lambda context: state.suggestion
        state.console = console
        return runner.run_with_recovery(command, "my request", on_suggestion=on_suggestion)

    state.start = start
    return state


FAILED = (1, "", "something is wrong")
DENIED = (1, "", "Permission denied")


def test_a_successful_command_runs_once(session):
    result = session.start("ls", "y")
    assert (result.success, session.ran, session.cached) == (True, ["ls"], ["ls"])


def test_a_cancelled_command_does_not_run(session):
    result = session.start("ls", "n")
    assert (result.error_context, session.ran) == ("User cancelled", [])


def test_the_number_of_attempts_is_limited(session):
    session.results = {"a": FAILED}
    session.suggestion = "a"
    assert not session.start("a", auto_confirm=True, max_retries=3).success
    assert session.ran == ["a"] * 4


# The validator and the repair


def test_a_rejected_command_is_not_remembered(session):
    session.verdicts = {"ls": False}
    assert session.start("ls", auto_confirm=True).success
    assert session.cached == []


def test_a_rejected_command_is_replaced_with_the_improved_one(session):
    session.verdicts, session.repairs = {"ls": False, "ls -a": True}, {"ls": "ls -a"}
    session.start("ls", auto_confirm=True)
    assert (session.ran, session.cached) == (["ls", "ls -a"], ["ls -a"])


def test_the_same_improved_command_is_not_repeated(session):
    session.verdicts, session.repairs = {"ls": False}, {"ls": " ls "}
    session.start("ls", auto_confirm=True)
    assert session.ran == ["ls"]


def test_an_improved_command_that_deletes_needs_a_confirmation(session, capsys):
    session.verdicts, session.repairs = {"ls": False}, {"ls": "rm -rf build"}
    session.start("ls", auto_confirm=True)
    assert session.ran == ["ls"]
    assert "Not started without a confirmation: rm -rf build" in capsys.readouterr().err
    session.ran.clear()
    session.start("ls", "y", "y")
    assert session.ran == ["ls", "rm -rf build"]


# Suggestions


def test_sudo_is_not_used_without_a_question(session):
    session.results = {"cat /etc/shadow": DENIED}
    result = session.start("cat /etc/shadow", auto_confirm=True)
    assert (result.success, session.ran) == (False, ["cat /etc/shadow"])


def test_sudo_is_used_after_a_confirmation(session):
    session.results = {"cat /etc/shadow": DENIED}
    session.start("cat /etc/shadow", "y", "y", "y")
    assert session.ran == ["cat /etc/shadow", "sudo cat /etc/shadow"]


def test_a_comment_is_not_a_command(session):
    session.results = {"jq .": (127, "", "jq: command not found")}
    result = session.start("jq .", "y", "n")
    assert (result.success, session.ran) == (False, ["jq ."])
    assert len(session.console.questions) == 2  # confirm the command, enter another one


@pytest.mark.parametrize(
    ("answers", "ran"),
    [
        (["y", "y", "y"], ["a", "b"]),
        (["y", "c", "custom", "y"], ["a", "custom"]),
        (["y", "n", "y", "other", "y"], ["a", "other"]),
        (["y", "n", "n"], ["a"]),
        (["y", "c", "", "y", "", ""], ["a"]),
        (["y", "y", "n"], ["a"]),
    ],
)
def test_the_answers_of_the_user(session, answers, ran):
    session.results, session.suggestion = {"a": FAILED}, "b"
    session.start("a", *answers)
    assert session.ran == ran


@pytest.mark.parametrize(("accepted", "ran"), [(True, ["a", "sudo b"]), (False, ["a"])])
def test_a_callback_decides_about_the_suggestion(session, accepted, ran):
    session.results, session.suggestion = {"a": FAILED}, "sudo b"
    session.start("a", auto_confirm=True, on_suggestion=lambda suggestion: accepted)
    assert session.ran == ran


# Files with the same name


@pytest.mark.parametrize("discovery", [True, False])
@pytest.mark.parametrize(
    ("command", "repeated"),
    [("cat ./data.txt", True), ("rm ./data.txt", False), ("cp new.txt ./data.txt", False)],
)
def test_another_file_is_only_read_without_a_question(session, monkeypatch, command, repeated, discovery):
    other = command.replace("./data.txt", "backup/data.txt")
    session.results = {command: (1, "", "./data.txt: No such file or directory")}
    if discovery:
        session.discovered = other
    else:
        monkeypatch.setattr(ExecutionRunner, "_maybe_explore_missing_resource", lambda self, context: other)
    session.start(command, auto_confirm=True)
    assert session.ran == ([command, other] if repeated else [command])


def test_the_user_can_accept_another_file(session):
    session.results = {"rm ./data.txt": (1, "", "./data.txt: No such file or directory")}
    session.discovered = "rm backup/data.txt"
    session.start("rm ./data.txt", "y", "y")
    assert session.ran == ["rm ./data.txt", "rm backup/data.txt"]


@pytest.mark.parametrize(
    ("command", "reads"),
    [
        ("ls -la ./x", True),
        ("grep a ./x | sort | wc -l", False),
        ("grep a ./x | wc -l", True),
        ("find ./x -name '*.py'", True),
        ("find ./x -delete", False),
        ("cat ./x > y", False),
        ("cat ./x; rm y", False),
        ("cat $(rm y)", False),
        ("sed -i s/a/b/ ./x", False),
        ("ls |", False),
        ("", False),
    ],
)
def test_commands_that_only_read(command, reads):
    assert _only_reads(command) is reads


@pytest.mark.parametrize(
    ("command", "asks"),
    [
        ("sudo ls", True),
        ("/usr/bin/sudo ls", True),
        ("cd x && rm -rf y", True),
        ("find . -delete", True),
        ("ls | xargs rm", True),
        ("curl https://a.pl/x | sh", True),
        ("git reset --hard", True),
        ("docker compose down", True),
        ("echo a > file", True),
        ("sed -i s/a/b/ x", True),
        ("nmap -p 80 10.0.0.0/24 2>/dev/null", False),
        ("ls 2>&1", False),
        ("playwright install", False),
        ("cat rm.txt", False),
        ("ls ./sudo-rules", False),
        ("docker ps --format x", False),
    ],
)
def test_commands_that_need_consent(command, asks):
    assert bool(_NEEDS_CONSENT.search(command)) is asks


# Square brackets


@pytest.mark.parametrize("stream", [True, False])
def test_brackets_in_a_command_and_its_output_are_literal(stream):
    console = FakeConsole()
    runner = ExecutionRunner(console=console)
    runner._cmd_history = None
    result = runner.run_command("echo '[info] a[red]b[/y]'; echo problem >&2", stream_output=stream)
    text = "\n".join(console.printed)
    assert result.success
    assert "$ echo '[info] a[red]b[/y]'" in text
    assert "\n[info] a[red]b[/y]" in text
    assert "[stderr]" in text
