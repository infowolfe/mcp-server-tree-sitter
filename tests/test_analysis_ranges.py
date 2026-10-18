"""Class ranges and import captures in analysis.py."""

import tempfile
from pathlib import Path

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
