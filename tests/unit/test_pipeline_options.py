"""Settings that earlier versions read from the environment."""

import os
import subprocess
import sys


def test_the_removed_enhanced_context_setting_does_not_break_commands():
    """NLP2CMD_USE_ENHANCED_CONTEXT=1 made every command fail (PLF-153)."""
    code = (
        "from nlp2cmd.generation.pipeline import RuleBasedPipeline\n"
        "print('command:', RuleBasedPipeline().process('usuń plik a.txt').command)"
    )
    env = {**os.environ, "NLP2CMD_USE_ENHANCED_CONTEXT": "1", "PYTHONPATH": os.pathsep.join(sys.path)}
    result = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stderr
    assert "command: rm a.txt" in result.stdout
