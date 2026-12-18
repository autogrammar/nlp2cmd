"""A value that the request does not give is reported, not guessed (PLF-167, PLF-168)."""

import pytest

from nlp2cmd.generation.pipeline import RuleBasedPipeline
from nlp2cmd.generation.template_generator import TemplateGenerator


@pytest.fixture(scope="module")
def pipeline():
    return RuleBasedPipeline()


@pytest.fixture(autouse=True)
def no_default_service(monkeypatch):
    monkeypatch.delenv("NLP2CMD_DEFAULT_SERVICE", raising=False)


@pytest.mark.parametrize(
    "text", ["usuń rekord 5 z tabeli users", "delete record from users", "DELETE FROM users"]
)
def test_delete_without_a_condition_is_not_a_command(pipeline, text):
    result = pipeline.process(text)
    assert (result.success, result.command) == (False, "")
    assert result.errors == ["Missing for delete: where"]


@pytest.mark.parametrize(
    "text", ["delete from users where id = 5", "usuń rekordy z tabeli users gdzie id = 5"]
)
def test_delete_with_a_condition(pipeline, text):
    assert pipeline.process(text).command == "DELETE FROM users WHERE id = '5';"


def test_select_needs_no_condition(pipeline):
    assert pipeline.process("pokaż dane z tabeli users").command == "SELECT * FROM users;"


@pytest.mark.parametrize("action", ["start", "stop", "restart", "status"])
def test_an_unnamed_service_is_reported(action):
    result = TemplateGenerator().generate("shell", f"service_{action}", {})
    assert (result.success, result.command) == (False, "")
    assert result.errors == [f"Missing for service_{action}: service"]


def test_the_default_service_of_the_user_is_used(monkeypatch):
    monkeypatch.setenv("NLP2CMD_DEFAULT_SERVICE", "ssh")
    assert TemplateGenerator().generate("shell", "service_stop", {}).command == "systemctl stop ssh"


@pytest.mark.parametrize(
    ("text", "command"),
    [
        ("zatrzymaj usługę ssh", "systemctl stop ssh"),
        ("zrestartuj usługę postgresql-14", "systemctl restart postgresql-14"),
        ("status usługi ssh", "systemctl status ssh"),
    ],
)
def test_a_named_service(pipeline, text, command):
    assert pipeline.process(text).command == command


def _service(text):
    return RuleBasedPipeline().extractor.extract(text, "shell").entities.get("service")


@pytest.mark.parametrize(
    ("text", "service"),
    [
        ("uruchom ponownie redis", "redis"),
        ("restart firefox", "firefox"),
        ("restart the ssh service", "ssh"),
        ("restart my-app.service please", "my-app.service"),
        ("restart serwis ssh", "ssh"),
        ("zrestartuj usługę", None),
        ("restart the service", None),
        ("zatrzymaj usługę", None),
    ],
)
def test_the_name_of_the_service(text, service):
    assert _service(text) == service
