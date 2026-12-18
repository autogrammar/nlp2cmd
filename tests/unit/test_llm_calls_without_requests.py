"""Local LLM calls work without the undeclared requests package (PLF-152)."""

from __future__ import annotations

import ast
import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import pytest

from nlp2cmd.automation.action_planner import ActionPlanner
from nlp2cmd.automation.shape_planner import ShapePlanner
from nlp2cmd.canvas_planner.config import CanvasLLMConfig
from nlp2cmd.canvas_planner.llm_client import _call_via_ollama
from nlp2cmd.cli.commands.doctor import NP2CMDDoctor, Status
from nlp2cmd.generation.evolutionary_cache import EvolutionaryCache

SRC = Path(__file__).resolve().parents[2] / "src"


@pytest.fixture
def ollama(monkeypatch, tmp_path):
    """A local stand-in for Ollama; set server.answer to the model output."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setitem(sys.modules, "requests", None)

    class Handler(BaseHTTPRequestHandler):
        def _reply(self, payload):
            body = json.dumps(payload).encode()
            self.send_response(self.server.status)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            self._reply({"models": [{"name": "test-model"}]})

        def do_POST(self):
            request = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self.server.prompts.append(request["prompt"])
            self._reply({"response": self.server.answer})

        def log_message(self, *args):
            pass

    server = HTTPServer(("127.0.0.1", 0), Handler)
    server.status, server.answer, server.prompts = 200, "", []
    server.url = f"http://127.0.0.1:{server.server_port}"
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield server
    server.shutdown()
    server.server_close()


def test_evolutionary_cache_asks_the_teacher(ollama, tmp_path):
    ollama.answer = "ls -la"
    cache = EvolutionaryCache(cache_dir=tmp_path, ollama_base=ollama.url, teacher_model="test-model")
    assert cache._ask_teacher("pokaż pliki", "shell") == "ls -la"
    assert len(ollama.prompts) == 1


def test_evolutionary_cache_reports_an_http_error(ollama, tmp_path):
    ollama.status = 500
    cache = EvolutionaryCache(cache_dir=tmp_path, ollama_base=ollama.url, teacher_model="test-model")
    with pytest.raises(Exception, match="500"):
        cache._ask_teacher("pokaż pliki", "shell")


def test_action_planner_sync_call(ollama):
    ollama.answer = '[{"action": "navigate", "params": {"url": "https://x.com"}}]'
    plan = ActionPlanner(ollama_url=ollama.url, model="test-model")._call_llm_sync("otwórz x.com")
    assert [step.action for step in plan.steps] == ["navigate"]


def test_shape_planner_call(ollama):
    ollama.answer = '[{"action": "draw_circle", "params": {"radius": 20}}]'
    steps = ShapePlanner(ollama_url=ollama.url, model="test-model")._query_llm_for_shape("koło")
    assert steps == [{"action": "draw_circle", "params": {"radius": 20}}]


def test_canvas_call(ollama):
    ollama.answer = "[]"
    config = CanvasLLMConfig.from_env(ollama_url=ollama.url, model="test-model")
    assert _call_via_ollama("narysuj koło", config) == "[]"


def test_doctor_lists_models_and_reports_a_stopped_server(ollama, monkeypatch):
    monkeypatch.setenv("NLP2CMD_PLANNER_MODEL", "test-model")
    doctor = NP2CMDDoctor()
    doctor.ollama_host = ollama.url
    assert doctor.check_ollama_models().status is Status.OK
    doctor.ollama_host = "http://127.0.0.1:1"
    assert doctor.check_ollama_models().message == "Cannot connect to Ollama server"


def test_cache_module_imports_without_requests():
    code = (
        f"import sys; sys.path.insert(0, {str(SRC)!r}); sys.modules['requests'] = None; "
        "import nlp2cmd.generation.evolutionary_cache"
    )
    subprocess.run([sys.executable, "-c", code], check=True, capture_output=True)


def test_source_does_not_import_requests():
    found = []
    for path in SRC.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else []
            if isinstance(node, ast.ImportFrom) and not node.level:
                names = [node.module or ""]
            if any(name.split(".")[0] == "requests" for name in names):
                found.append(f"{path.relative_to(SRC)}:{node.lineno}")
    assert found == []
