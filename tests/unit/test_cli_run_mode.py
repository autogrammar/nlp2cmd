"""Characterization tests for the CLI run mode (PLF-135)."""

from __future__ import annotations

import json
from types import SimpleNamespace

import pytest

import nlp2cmd.cli.commands.run as run_module
import nlp2cmd.context.disambiguator as disambiguator_module
import nlp2cmd.generation.pipeline as pipeline_module
import nlp2cmd.pipeline_runner as pipeline_runner_module
import nlp2cmd.utils.playwright_installer as installer_module

URL = "https://example.com"


def _outcome(success=True, *, data=None, error=None):
    return SimpleNamespace(success=success, data=data, error=error, duration_ms=1.0)


def _generated(domain="shell", intent="list", command="ls", success=True, plan=None):
    return SimpleNamespace(
        domain=domain, intent=intent, command=command, success=success, action_plan=plan, errors=["no intent"]
    )


class World:
    """Replaces everything around the run mode and records what it does."""

    def __init__(self):
        self.statuses: list[dict] = []
        self.printed: list[str] = []
        self.shell: list[str] = []
        self.browser: list[tuple[dict, bool]] = []
        self.plans: list = []
        self.opened: list[str] = []
        self.history = SimpleNamespace(from_history=False, selected_command=None, selected_query=None)
        self.generated = _generated()
        self.repaired = None
        self.outcomes = [_outcome()]
        self.answer = "n"
        self.playwright = True
        self.doctor_runs = 0

    def next_outcome(self):
        return self.outcomes.pop(0) if len(self.outcomes) > 1 else self.outcomes[0]

    def status_names(self):
        return [payload["status"] for payload in self.statuses]

    def run(self, query, **options):
        defaults = {
            "dsl": "auto",
            "appspec": None,
            "auto_confirm": False,
            "no_submit": False,
            "execute_web": False,
            "auto_install": False,
            "auto_repair": False,
        }
        return run_module.handle_run_mode(query, **{**defaults, **options})


@pytest.fixture
def world(monkeypatch, tmp_path):
    monkeypatch.setenv("NLP2CMD_CONFIG_DIR", str(tmp_path))
    monkeypatch.setenv("HOME", str(tmp_path))  # site approvals are stored there
    world = World()

    class FakePipeline:
        def process(self, query):
            return world.generated

        def process_with_llm_repair(self, query, **options):
            return world.repaired

    class FakeRunner:
        def __init__(self, **options):
            pass

        def run(self, ir, *, confirm, **options):
            world.browser.append((json.loads(ir.dsl), confirm))
            return world.next_outcome()

        def execute_action_plan_dispatch(self, plan, **options):
            world.plans.append(plan)
            return world.next_outcome()

    class FakeShell:
        def __init__(self, **options):
            pass

        def run_with_recovery(self, command, query):
            world.shell.append(command)
            return SimpleNamespace(success=True, error_context=None)

    def doctor(*, only_output=False):
        world.doctor_runs += 1
        return True

    console = SimpleNamespace(
        print=lambda *args, **options: world.printed.append(str(args[0])), input=lambda prompt: world.answer
    )
    history = SimpleNamespace(disambiguate=lambda query, auto_select: world.history)
    monkeypatch.setattr(disambiguator_module, "CommandDisambiguator", lambda console: history)
    monkeypatch.setattr(pipeline_module, "RuleBasedPipeline", FakePipeline)
    monkeypatch.setattr(pipeline_runner_module, "PipelineRunner", FakeRunner)
    monkeypatch.setattr(installer_module, "ensure_playwright_installed", lambda **options: world.playwright)
    monkeypatch.setattr(run_module, "ExecutionRunner", FakeShell)
    monkeypatch.setattr(run_module, "console", console)
    monkeypatch.setattr(run_module, "print_yaml_block", lambda payload, console: world.statuses.append(payload))
    monkeypatch.setattr(run_module, "_timed_default_no", lambda **prompts: world.answer)
    monkeypatch.setattr(run_module, "_fallback_open_url_from_query", world.opened.append)
    monkeypatch.setattr(run_module, "_run_doctor_fallback", doctor)
    return world


def test_shell_command_is_executed(world):
    world.run("pokaż pliki")
    assert world.shell == ["ls"]
    assert world.browser == []
    assert world.statuses == [{"status": "detected", "domain": "shell", "intent": "list"}]


def test_sql_is_printed_but_not_executed(world, capsys):
    world.generated = _generated("sql", "select", "SELECT 1")
    world.run("pokaż klientów", only_output=True)
    assert capsys.readouterr().out == "SELECT 1\n"
    assert world.shell == []


def test_failed_generation_stops_the_run(world, capsys):
    world.generated = _generated(success=False, command="rm -rf /tmp/demo")
    world.run("cokolwiek")
    with pytest.raises(SystemExit):
        world.run("cokolwiek", only_output=True)
    assert "could not generate" in capsys.readouterr().err
    assert world.shell == []


def test_auto_repair_never_executes_a_failed_command(world, monkeypatch):
    def forbidden(*args, **options):
        raise AssertionError("a command that failed generation was executed")

    monkeypatch.setattr("subprocess.Popen", forbidden)
    world.generated = world.repaired = _generated(success=False, command="rm -rf /tmp/demo")
    world.run("cokolwiek", auto_repair=True)
    assert world.shell == []


def test_command_repaired_by_the_llm_is_executed(world):
    world.generated = _generated(success=False, command="")
    world.repaired = _generated(command="ls -la")
    world.run("cokolwiek", auto_repair=True)
    assert world.shell == ["ls -la"]


def test_command_from_history_replaces_generation(world):
    world.history = SimpleNamespace(from_history=True, selected_command=" du -sh ", selected_query="old query")
    world.run("ile miejsca")
    assert world.shell == ["du -sh"]


@pytest.mark.parametrize(("answer", "executed"), [("", 1), ("n", 0)])
def test_web_command_from_history_needs_consent(world, answer, executed):
    command = json.dumps({"dsl": "dom_dql.v1", "action": "goto", "url": URL})
    world.history = SimpleNamespace(from_history=True, selected_command=command, selected_query="old query")
    world.answer = answer
    world.run("otwórz stronę")
    assert len(world.browser) == executed
    assert world.shell == []


def test_browser_query_runs_in_the_browser(world):
    world.generated = _generated("browser", "navigate", "xdg-open")
    world.run(f"otwórz {URL}")
    assert world.browser[0][0]["url"] == URL
    assert world.status_names()[-1] == "browser_automation_completed"
    assert world.shell == []


def test_plain_open_url_stays_in_the_shell(world):
    world.generated = _generated("shell", "open_url", "xdg-open x")
    world.run("otwórz example.com")
    assert world.shell == ["xdg-open x"]


def test_failed_browser_run_opens_the_url_instead(world):
    world.outcomes = [_outcome(False, error="broken")]
    world.run(f"otwórz {URL}", dsl="browser")
    assert world.opened == [f"otwórz {URL}"]
    assert world.statuses[-1] == {"status": "browser_automation_failed", "error": "broken"}


def test_missing_playwright_opens_the_url_instead(world):
    world.playwright = False
    world.run(f"otwórz {URL}", dsl="browser")
    assert world.browser == []
    assert world.opened == [f"otwórz {URL}"]


def test_no_submit_removes_enter_and_submit(world):
    query = f'otwórz {URL} i wpisz "abc" i naciśnij enter'
    world.run(query, dsl="browser")
    world.run(query, dsl="browser", no_submit=True)
    sent, kept = ([action["action"] for action in payload["actions"]] for payload, _ in world.browser)
    assert "press" in sent
    assert kept == [action for action in sent if action not in ("press", "submit")]


@pytest.mark.parametrize(
    ("answer", "confirmations"), [("y", [False, True]), ("n", [False]), ("always", [False, True])]
)
def test_submitting_a_form_needs_consent(world, answer, confirmations):
    request = _outcome(False, data={"requires_confirmation": True, "confirmation_reason": "submit", "url": URL})
    world.outcomes = [request, _outcome()]
    world.answer = answer
    world.run(f"otwórz {URL}", dsl="browser")
    assert [confirm for _, confirm in world.browser] == confirmations


def test_always_is_remembered_for_the_site(world):
    request = _outcome(False, data={"requires_confirmation": True, "confirmation_reason": "submit", "url": URL})
    for answer in ("always", "n"):
        world.answer = answer
        world.outcomes = [request, _outcome()]
        world.run(f"otwórz {URL}", dsl="browser")
    assert [confirm for _, confirm in world.browser] == [False, True, False, True]


def test_multi_step_plan_is_retried_after_the_doctor(world):
    plan = SimpleNamespace(steps=[SimpleNamespace(action="desktop_wait")], query="q")
    world.generated = _generated("multi_step", "rules", plan=plan)
    world.outcomes = [_outcome(False, error="broken"), _outcome(data={"execution_artifacts": {"a": 1}})]
    world.playwright = False  # desktop plans do not need it
    world.run("zrób coś", auto_repair=True)
    assert world.plans == [plan, plan]
    assert world.doctor_runs == 1
    assert world.statuses[-1] == {
        "status": "multistep_plan_completed",
        "success": True,
        "error": "",
        "execution_artifacts": {"a": 1},
    }


def test_browser_plan_needs_playwright(world):
    plan = SimpleNamespace(steps=[SimpleNamespace(action="navigate")], query="q")
    world.generated = _generated("multi_step", "rules", plan=plan)
    world.playwright = False
    world.run("zrób coś")
    assert world.plans == []
    assert world.status_names()[-1] == "browser_automation_skipped"
