"""query_code reports real failures and keeps caller options."""

import tempfile
from pathlib import Path

import pytest
import tree_sitter

from mcp_server_tree_sitter.di import get_container
from mcp_server_tree_sitter.exceptions import QueryError, SecurityError
from mcp_server_tree_sitter.models.project import Project
from mcp_server_tree_sitter.tools import search as search_mod
from mcp_server_tree_sitter.tools.search import query_code

NAME_AND_BODY = "(function_definition name: (identifier) @name body: (block) @body)"


@pytest.fixture
def project():
    """Two Python files under a project root that is not discovered via .git."""
    container = get_container()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "a.py").write_text("def alpha():\n    return 1\n")
        (root / "b.py").write_text("def beta():\n    return 2\n")
        yield Project("query-code", root), container.language_registry, container.tree_cache


def test_bad_project_query_raises(project) -> None:
    """A query that cannot compile is an error, including when no file is named."""
    proj, registry, cache = project
    with pytest.raises(tree_sitter.QueryError, match="Unexpected EOF"):
        query_code(proj, "(((", registry, cache, language="python")


def test_bad_file_query_is_not_wrapped(project) -> None:
    """A compile error stays a tree-sitter QueryError on the single-file path."""
    proj, registry, cache = project
    with pytest.raises(tree_sitter.QueryError, match="Unexpected EOF"):
        query_code(proj, "(((", registry, cache, file_path="a.py", language="python")


def test_missing_file_is_a_query_error(project) -> None:
    """Opening a missing file is an OSError and is reported as QueryError."""
    proj, registry, cache = project
    with pytest.raises(QueryError, match=r"Error querying missing\.py"):
        query_code(proj, "(identifier) @id", registry, cache, file_path="missing.py", language="python")


def test_project_query_does_not_hide_a_programming_error(project, monkeypatch) -> None:
    """A programming error during a project query propagates."""
    proj, registry, cache = project

    def boom(*_args, **_kwargs):
        raise RuntimeError("boom")

    monkeypatch.setattr(search_mod, "parse_source", boom)
    with pytest.raises(RuntimeError, match="boom"):
        query_code(proj, "(identifier) @id", registry, cache, language="python")


def test_unreadable_file_is_skipped(project, monkeypatch) -> None:
    """One file that cannot be read is skipped. The other file still matches."""
    proj, registry, cache = project
    real_open = open

    def failing_open(path, *args, **kwargs):
        if str(path).endswith("b.py"):
            raise OSError("unreadable")
        return real_open(path, *args, **kwargs)

    monkeypatch.setattr("builtins.open", failing_open)
    results = query_code(
        proj,
        NAME_AND_BODY,
        registry,
        cache,
        language="python",
        capture_filter="name",
        compact=True,
    )
    texts = [item["text"] for item in results]
    assert "alpha" in texts
    assert "beta" not in texts


def test_denied_file_is_skipped(project, monkeypatch) -> None:
    """SecurityError on one file does not drop matches from the others."""
    proj, registry, cache = project
    real_validate = search_mod.validate_file_access

    def deny_b(path, root):
        if Path(path).name == "b.py":
            raise SecurityError("denied")
        return real_validate(path, root)

    monkeypatch.setattr(search_mod, "validate_file_access", deny_b)
    results = query_code(
        proj,
        NAME_AND_BODY,
        registry,
        cache,
        language="python",
        capture_filter="name",
        compact=True,
    )
    texts = [item["text"] for item in results]
    assert texts == ["alpha"]


def test_project_query_keeps_capture_filter_and_compact(project) -> None:
    """A project-wide query applies capture_filter and compact."""
    proj, registry, cache = project
    results = query_code(
        proj,
        NAME_AND_BODY,
        registry,
        cache,
        language="python",
        capture_filter="name",
        compact=True,
    )
    assert {item["capture"] for item in results} == {"name"}
    assert {item["text"] for item in results} == {"alpha", "beta"}
    assert all(set(item) == {"capture", "text"} for item in results)
