"""Regression tests for the learning benchmark helper extraction."""
from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "benchmarks/learning_benchmark.py"


def _load(monkeypatch):
    cache_mod = types.ModuleType("nlp2cmd.generation.evolutionary_cache")
    cache_mod.EvolutionaryCache = object
    cache_mod.LookupResult = object
    cache_mod.detect_domain = lambda text: "shell"
    monkeypatch.setitem(sys.modules, "nlp2cmd", types.ModuleType("nlp2cmd"))
    monkeypatch.setitem(sys.modules, "nlp2cmd.generation", types.ModuleType("nlp2cmd.generation"))
    monkeypatch.setitem(sys.modules, "nlp2cmd.generation.evolutionary_cache", cache_mod)
    name = "learning_benchmark_contract"
    spec = importlib.util.spec_from_file_location(name, EXAMPLE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


class _Result:
    def __init__(self, command, source, elapsed_ms, cached):
        self.command = command
        self.source = source
        self.elapsed_ms = elapsed_ms
        self.cached = cached


class _Cache:
    def __init__(self, cache_dir, teacher_model, enable_llm):
        self.cache_dir = cache_dir
        self.teacher_model = teacher_model
        self.enable_llm = enable_llm
        self.calls = []
        self.hits = 0

    def lookup(self, query, domain=None):
        self.calls.append((query, domain))
        hit = self.hits > 0
        self.hits += 1
        return _Result(f"cmd:{query}", "cache" if hit else "llm_teacher", 10.0 if hit else 100.0, hit)

    def get_stats(self):
        return {"hit_rate_pct": 50, "cached_entries": 2}


def test_helpers_preserve_round_shape_and_summary(monkeypatch, tmp_path):
    module = _load(monkeypatch)
    monkeypatch.setattr(module, "QUERIES", {"shell": ["a", "b"], "docker": ["c"]})
    monkeypatch.setattr(module, "NUM_ROUNDS", 2)
    monkeypatch.setattr(module, "EvolutionaryCache", _Cache)
    results = module.run_learning_benchmark(teacher_model="qwen", cache_dir=tmp_path / "cache")
    assert results["config"] == {
        "domains": 2, "queries_per_domain": 2, "rounds": 2, "total_queries": 6,
        "teacher_model": "qwen", "cache_dir": str(tmp_path / "cache"),
    }
    assert len(results["rounds"]) == 2 and len(results["per_query"]) == 6
    assert results["rounds"][0]["label"] == "COLD (LLM teacher)"
    assert results["rounds"][1]["label"] == "WARM (mixed)"
    assert sum(r["cache_hits"] for r in results["rounds"]) == 5
    assert results["summary"]["cache_hit_rate_pct"] == 50
    assert results["summary"]["cached_entries"] == 2
    assert (tmp_path / "cache").is_dir()


def test_all_queries_and_summary_are_deterministic(monkeypatch):
    module = _load(monkeypatch)
    monkeypatch.setattr(module, "QUERIES", {"a": ["x", "y"], "b": ["z"]})
    assert module._all_queries() == [("a", "x"), ("a", "y"), ("b", "z")]
    summary = module._summary(
        [
            {"avg_time_ms": 100.0, "total_time_ms": 300.0},
            {"avg_time_ms": 20.0, "total_time_ms": 60.0},
            {"avg_time_ms": 10.0, "total_time_ms": 30.0},
        ],
        {"hit_rate_pct": 25, "cached_entries": 1},
    )
    assert summary["speedup_factor"] == 10.0
    assert summary["total_time_saved_ms"] == 270.0
