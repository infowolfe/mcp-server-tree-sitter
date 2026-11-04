"""Class ranges and import captures in analysis.py."""

import tempfile
from pathlib import Path

import pytest

from mcp_server_tree_sitter.di import get_container
from mcp_server_tree_sitter.models.project import Project
from mcp_server_tree_sitter.tools.analysis import extract_symbols, find_dependencies


def _project(source: str):
    container = get_container()
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    (root / "sample.py").write_text(source)
    project = Project("analysis-ranges", root)
    return tmp, project, container.language_registry


def test_exclude_class_methods_uses_the_class_span() -> None:
    """A short class does not swallow the next function, and a long class still hides its methods."""
    padding = "\n".join("        x = 1" for _ in range(40))
    source = f"""
class Tiny:
    def method(self):
        return 1

def after_tiny():
    return 2

class Long:
    def early(self):
        return 1
{padding}
    def late(self):
        return 2

def after_long():
    return 3
"""
    tmp, project, registry = _project(source)
    try:
        symbols = extract_symbols(project, "sample.py", registry, exclude_class_methods=True)
    finally:
        tmp.cleanup()

    names = [item["name"] for item in symbols["functions"]]
    assert "after_tiny" in names
    assert "after_long" in names
    assert "method" not in names
    assert "early" not in names
    assert "late" not in names


def test_dependencies_come_from_import_captures() -> None:
    """Module names come from the import captures, including alias, relative, grouped, and star imports."""
    source = """
import numpy as np
from .pkg import name
from os import (
    path as p,
    sep,
)
from os import *
from ..pkg import name as alias
"""
    tmp, project, registry = _project(source)
    try:
        dependencies = find_dependencies(project, "sample.py", registry)
    finally:
        tmp.cleanup()

    modules = set(dependencies["module"])
    assert {"numpy", ".pkg", "os", "..pkg"} <= modules
    assert "np" not in modules
    assert "alias" not in modules
    assert "p" not in modules


def test_symbol_read_error_fails_the_call(monkeypatch) -> None:
    """A symbol-node read error fails the call and is not cached as a short list."""
    source = "def hello_symbol_read_error_probe():\n    return 1\n"
    tmp, project, registry = _project(source)

    def unreadable(*_args, **_kwargs):
        raise RuntimeError("unreadable node")

    monkeypatch.setattr("mcp_server_tree_sitter.tools.analysis.get_node_text", unreadable)
    try:
        with pytest.raises(ValueError, match="Error extracting symbols") as extracted:
            extract_symbols(project, "sample.py", registry)
        assert isinstance(extracted.value.__cause__, RuntimeError)
        monkeypatch.undo()
        symbols = extract_symbols(project, "sample.py", registry)
    finally:
        tmp.cleanup()

    names = [item["name"] for item in symbols["functions"]]
    assert "hello_symbol_read_error_probe" in names


def test_import_read_error_fails_the_call(monkeypatch) -> None:
    """An import-node read error fails the call and is not cached as a short list."""
    source = "import os  # import-read-error-probe-7f3a\n"
    tmp, project, registry = _project(source)

    def unreadable(*_args, **_kwargs):
        raise RuntimeError("unreadable node")

    monkeypatch.setattr("mcp_server_tree_sitter.tools.analysis.get_node_text", unreadable)
    try:
        with pytest.raises(ValueError, match="Error finding dependencies") as found:
            find_dependencies(project, "sample.py", registry)
        assert isinstance(found.value.__cause__, RuntimeError)
        monkeypatch.undo()
        dependencies = find_dependencies(project, "sample.py", registry)
    finally:
        tmp.cleanup()

    assert "os" in dependencies["module"]
