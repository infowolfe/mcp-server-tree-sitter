"""The test helper find_similar_code uses AST similarity and its threshold."""

from pathlib import Path

from mcp_server_tree_sitter.models.project import Project
from tests.test_helpers import find_similar_code

SNIPPET = "def greet(name):\n    return name\n"


def test_helper_find_similar_code_honors_threshold(tmp_path: Path, monkeypatch) -> None:
    """A threshold above every score returns nothing. A lower threshold returns the match."""
    (tmp_path / "a.py").write_text(SNIPPET)
    project = Project("helper-sim", tmp_path)

    class Registry:
        def get_project(self, _name: str) -> Project:
            return project

    monkeypatch.setattr("tests.test_helpers.get_project_registry", Registry)

    matched = find_similar_code("helper-sim", SNIPPET, language="python", threshold=0.3)
    excluded = find_similar_code("helper-sim", SNIPPET, language="python", threshold=1.1)

    assert matched
    assert all(item["similarity"] >= 0.3 for item in matched)
    assert excluded == []
