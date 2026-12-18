"""The route that RuleBasedPipeline.process takes for a request (PLF-145)."""

from types import SimpleNamespace

import pytest

from nlp2cmd.generation.pipeline import RuleBasedPipeline


class FakeCache:
    def __init__(self, plan=None):
        self.plan, self.lookups, self.stored = plan, [], []

    def lookup_multistep(self, text):
        self.lookups.append(text)
        return self.plan

    def store_multistep(self, text, plan):
        self.stored.append((text, plan))


def _plan(*actions, source="rules"):
    return SimpleNamespace(steps=[SimpleNamespace(action=a) for a in actions], confidence=0.7, source=source)


@pytest.fixture
def pipeline():
    """Pipeline without a cached plan and with a request that is never complex."""
    p = RuleBasedPipeline()
    p._evolutionary_cache, p._evolutionary_cache_loaded = FakeCache(), True
    p._complex_detector_loaded = p._action_planner_loaded = True
    p._complex_detector = SimpleNamespace(analyze=lambda text: SimpleNamespace(is_complex=False, intents=[]))
    p._action_planner = SimpleNamespace(decompose_sync=lambda text, intents: None)
    p.recorded = []
    p.metrics = SimpleNamespace(record_result=p.recorded.append)
    return p


def _complex(pipeline, plan):
    pipeline._complex_detector = SimpleNamespace(
        analyze=lambda text: SimpleNamespace(is_complex=True, intents=["a", "b"])
    )
    pipeline._action_planner = SimpleNamespace(decompose_sync=lambda text, intents: plan)


def test_a_cached_plan_is_used(pipeline):
    pipeline._evolutionary_cache.plan = plan = _plan("click")
    result = pipeline.process("zrób coś")
    assert (result.domain, result.intent, result.source) == ("multi_step", "cached_plan", "multistep_cache")
    assert (result.success, result.action_plan, result.confidence) == (True, plan, 0.7)
    assert pipeline.recorded == [result]


@pytest.mark.parametrize(
    ("text", "looked_up"),
    [
        ("usuń plik a.txt", True),
        ("otwórz przeglądarkę", False),
        ("otwórz github.com", False),
        ("otwórz github.com i kliknij login", True),
        ("otwórz github.com potem zaloguj", True),
        ("pobierz klucz api z openrouter.ai do .env", True),
        ("narysuj dom na jspaint.app", False),
        ("użyj firefox już otwartego i kliknij login", False),
    ],
)
def test_simple_browser_requests_skip_the_plan_cache(pipeline, text, looked_up):
    pipeline.process(text)
    assert bool(pipeline._evolutionary_cache.lookups) is looked_up


@pytest.mark.parametrize(("action", "source"), [("extract_api_key", None), ("click", "multistep_cache")])
def test_an_outdated_plan_for_an_api_key_is_ignored(pipeline, action, source):
    pipeline._evolutionary_cache.plan = _plan("navigate", action)
    result = pipeline.process("zapisz klucz api do .env")
    assert (result.source == "multistep_cache") is (source is not None)


def test_a_new_plan_is_used_and_cached(pipeline):
    plan = _plan("navigate", "click", source="planner")
    _complex(pipeline, plan)
    result = pipeline.process("otwórz github.com i kliknij login")
    assert (result.domain, result.intent, result.source) == ("multi_step", "planner", "planner")
    assert pipeline._evolutionary_cache.stored == [("otwórz github.com i kliknij login", plan)]
    assert pipeline.recorded == [result]


@pytest.mark.parametrize("plan", [None, _plan()])
def test_a_request_without_steps_becomes_a_single_command(pipeline, plan):
    _complex(pipeline, plan)
    result = pipeline.process("usuń plik a.txt")
    assert result.command == "rm a.txt"
    assert pipeline._evolutionary_cache.stored == []


def test_a_drawing_is_planned_but_not_read_from_the_cache(pipeline):
    plan = _plan("draw")
    _complex(pipeline, plan)
    assert pipeline.process("narysuj dom na jspaint.app").action_plan is plan
    assert pipeline._evolutionary_cache.lookups == []


def test_an_unknown_request(pipeline):
    result = pipeline.process("qwerty zxcvb")
    assert (result.success, result.errors) == (False, ["No intent detected"])
    assert "Unknown command" in result.command
    assert pipeline.recorded == []


def test_an_error_is_reported_and_recorded(pipeline):
    def fail(text):
        raise RuntimeError("broken")

    pipeline.detector.detect = fail
    result = pipeline.process("usuń plik a.txt")
    assert (result.success, result.errors) == (False, ["Pipeline error: broken"])
    assert pipeline.recorded == [result]


def test_a_browser_request_uses_the_adapter(pipeline):
    result = pipeline.process("otwórz stronę github.com")
    assert (result.domain, result.success, result.source) == ("browser", True, "adapter")
    assert "github.com" in result.command


def test_a_browser_request_falls_back_to_the_template(pipeline, monkeypatch):
    import nlp2cmd.adapters as adapters

    def fail():
        raise RuntimeError("no browser")

    monkeypatch.setattr(adapters, "BrowserAdapter", fail)
    result = pipeline.process("otwórz stronę github.com")
    assert result.source != "adapter"
    assert result.warnings[0] == "Browser adapter failed, falling back to template: no browser"


def test_an_unsupported_domain_uses_the_shell_templates(pipeline):
    pipeline.detector.detect = lambda text: SimpleNamespace(
        matched=True, domain="unheard", intent="list_processes", confidence=0.6, entities={}
    )
    result = pipeline.process("procesy")
    assert "Mapped unsupported domain 'unheard' to 'shell'" in result.warnings
    assert result.confidence <= 0.6


@pytest.mark.parametrize(("text", "saved"), [("usuń plik a.txt", 1), ("usuń plik", 0)])
def test_only_a_successful_command_is_saved(pipeline, text, saved):
    calls = []
    pipeline.persist_results, pipeline._persist_result = True, calls.append
    result = pipeline.process(text)
    assert len(calls) == saved
    assert pipeline.recorded == [result]
