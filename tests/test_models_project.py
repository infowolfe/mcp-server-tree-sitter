"""Path containment for Project.get_file_path."""

from pathlib import Path

import pytest

from mcp_server_tree_sitter.exceptions import ProjectError
from mcp_server_tree_sitter.models.project import Project


def test_get_file_path_rejects_a_sibling_with_the_same_prefix(tmp_path: Path) -> None:
    """A directory named proj-secrets is not inside proj."""
    project_dir = tmp_path / "proj"
    sibling_dir = tmp_path / "proj-secrets"
    project_dir.mkdir()
    sibling_dir.mkdir()
    (project_dir / "ok.py").write_text("ok = 1\n")
    (project_dir / "nested").mkdir()
    (project_dir / "nested" / "ok.py").write_text("ok = 2\n")
    (sibling_dir / "secret.py").write_text("secret = 1\n")

    project = Project("demo", project_dir)

    assert project.get_file_path("ok.py") == (project_dir / "ok.py").resolve()
    assert project.get_file_path("nested/ok.py") == (project_dir / "nested" / "ok.py").resolve()

    with pytest.raises(ProjectError):
        project.get_file_path("../proj-secrets/secret.py")
