"""Path containment for validate_file_access."""

from pathlib import Path

import pytest

from mcp_server_tree_sitter.exceptions import SecurityError
from mcp_server_tree_sitter.utils.security import validate_file_access


def test_validate_file_access_rejects_a_sibling_with_the_same_prefix(tmp_path: Path) -> None:
    """A directory named proj-secrets is not inside proj."""
    project_dir = tmp_path / "proj"
    sibling_dir = tmp_path / "proj-secrets"
    project_dir.mkdir()
    sibling_dir.mkdir()
    inside = project_dir / "ok.py"
    inside.write_text("ok = 1\n")
    secret = sibling_dir / "secret.py"
    secret.write_text("secret = 1\n")

    validate_file_access(inside, project_dir)

    with pytest.raises(SecurityError):
        validate_file_access(secret, project_dir)
