"""The pipeline recognizes the patterns that the caller adds (PLF-163)."""

import pytest

from nlp2cmd.generation.pipeline import RuleBasedPipeline, create_pipeline

PATTERNS = {"shell": {"frobnicate": ["frobnicate", "zafrobnikuj"]}}


@pytest.mark.parametrize(
    "create",
    [lambda: create_pipeline(custom_patterns=PATTERNS), lambda: RuleBasedPipeline(patterns=PATTERNS)],
    ids=["create_pipeline", "RuleBasedPipeline"],
)
@pytest.mark.parametrize("text", ["frobnicate", "zafrobnikuj to teraz"])
def test_a_custom_intent_is_recognized(create, text):
    pipeline = create()
    pipeline.template_generator.add_template("shell", "frobnicate", "frob --all")
    result = pipeline.process(text)
    assert (result.domain, result.intent, result.success) == ("shell", "frobnicate", True)
    assert result.command == "frob --all"


def test_the_built_in_patterns_still_work():
    assert create_pipeline(custom_patterns=PATTERNS).process("usuń plik a.txt").command == "rm a.txt"


def test_a_custom_pattern_does_not_reach_other_pipelines():
    create_pipeline(custom_patterns=PATTERNS)
    assert create_pipeline().process("frobnicate").errors == ["No intent detected"]
