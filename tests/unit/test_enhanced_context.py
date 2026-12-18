"""The enhanced context module is gone (PLF-153).

The module read its data files from a fixed path of one old checkout, so an
installed package could never find a pattern. The pipeline stopped using it in
#142 and this ticket removes the module itself.
"""

from __future__ import annotations

import importlib.util

from nlp2cmd.generation import pipeline_components


def test_the_enhanced_context_module_is_not_available() -> None:
    assert importlib.util.find_spec("nlp2cmd.generation.enhanced_context") is None


def test_the_pipeline_components_no_longer_define_the_enhanced_context_switch() -> None:
    assert not hasattr(pipeline_components, "ENHANCED_CONTEXT_AVAILABLE")
    assert not hasattr(pipeline_components, "_DEFAULT_USE_ENHANCED_CONTEXT")
