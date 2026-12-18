"""Debug messages are printed only when debugging is enabled (PLF-150)."""

from __future__ import annotations

import ast
from pathlib import Path

SRC = Path(__file__).resolve().parents[2] / "src" / "nlp2cmd"


def _unguarded_debug_prints(source: str) -> list[int]:
    """Lines of print(...DEBUG...) calls with no enclosing debug condition."""
    found: list[int] = []

    def visit(node: ast.AST, guarded: bool) -> None:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            guarded = False
        elif isinstance(node, ast.If) and "debug" in ast.unparse(node.test).lower():
            for child in node.body:
                visit(child, True)
            for child in node.orelse:
                visit(child, guarded)
            return
        elif isinstance(node, ast.Call) and getattr(node.func, "id", "") == "print" and not guarded:
            if any("DEBUG" in ast.unparse(arg) for arg in node.args):
                found.append(node.lineno)
        for child in ast.iter_child_nodes(node):
            visit(child, guarded)

    visit(ast.parse(source), False)
    return found


def test_detector_tells_guarded_prints_apart():
    source = "if _DEBUG:\n    print('DEBUG a')\nelse:\n    print('DEBUG b')\nprint('DEBUG c')\nprint('x')\n"
    assert _unguarded_debug_prints(source) == [4, 5]


def test_source_has_no_unguarded_debug_prints():
    found = {
        f"{path.relative_to(SRC)}:{line}"
        for path in SRC.rglob("*.py")
        for line in _unguarded_debug_prints(path.read_text(encoding="utf-8"))
    }
    assert found == set()
