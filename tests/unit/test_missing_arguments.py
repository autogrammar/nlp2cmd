"""Values named in a request reach the generated command (PLF-158)."""

from __future__ import annotations

import pytest

from nlp2cmd.generation.pipeline import RuleBasedPipeline


@pytest.fixture(scope="module")
def pipeline():
    return RuleBasedPipeline()


@pytest.mark.parametrize(
    ("query", "command"),
    [
        ("usuń plik a.txt", "rm a.txt"),
        ("proszę usuń plik /tmp/a.txt.", "rm /tmp/a.txt"),
        ("delete file notes.md", "rm notes.md"),
        ("chmod 644 notes.md", "chmod 644 notes.md"),
        ("chmod u+x run.sh", "chmod u+x run.sh"),
        ("change permissions of run.sh to 755", "chmod 755 run.sh"),
        ("zmień uprawnienia pliku run.sh na 755", "chmod 755 run.sh"),
        ("usuń pod nginx", "kubectl delete pods nginx"),
        ("delete pod nginx in namespace prod", "kubectl delete pods nginx -n prod"),
        ("describe pod api", "kubectl describe pods api"),
        ("pokaż logi poda api", "kubectl logs api --tail=100"),
        ("skaluj deployment web do 3", "kubectl scale deployment/web --replicas=3"),
        ("scale deployment web to 3 replicas", "kubectl scale deployment/web --replicas=3"),
        ("show pod status", "kubectl get pods"),
        ("pokaż pody w namespace prod", "kubectl get pods -n prod"),
        ("docker stop web", "docker stop web"),
        ("docker logs web", "docker logs web"),
    ],
)
def test_value_reaches_the_command(pipeline, query, command):
    result = pipeline.process(query)
    assert result.success, result.errors
    assert result.command == command


@pytest.mark.parametrize(
    "query",
    [
        "usuń plik a.txt i b.txt",
        "usuń plik inny niż a.txt",
        "usuń wszystkie pliki oprócz a.txt",
        "delete all files except a.txt",
        "usuń plik a.txt;reboot",
        "usuń plik $(a.txt)",
    ],
)
def test_request_that_is_not_for_one_file_names_no_file(pipeline, query):
    assert "a.txt" not in (pipeline.process(query).command or "")


def test_delete_request_never_lists_instead(pipeline):
    for query in ("delete all pods", "usuń deployment web", "kubectl delete pod nginx"):
        assert pipeline.process(query).intent == "delete"
