"""Security utilities for mcp-server-tree-sitter."""

from pathlib import Path

from ..api import get_config
from ..exceptions import SecurityError
from .path import safe_relative_path


def validate_file_access(file_path: str | Path, project_root: str | Path) -> None:
    """Validate a file can be safely accessed.

    Args:
        file_path: Path to validate
        project_root: Project root directory

    Raises:
        SecurityError: If path fails validation
    """
    # Always get a fresh config for each validation
    config = get_config()

    path_obj = Path(file_path)
    root_obj = Path(project_root)

    # Normalize paths to prevent directory traversal
    try:
        normalized_path = path_obj.resolve()
        normalized_root = root_obj.resolve()
    except (ValueError, OSError) as e:
        raise SecurityError(f"Invalid path: {e}") from e

    # Compare resolved components. A string prefix treats proj-secrets as inside proj.
    try:
        safe_relative_path(normalized_path, normalized_root)
    except ValueError as e:
        raise SecurityError(f"Access denied: {file_path} is outside project root") from e

    # Check excluded directories
    for excluded in config.security.excluded_dirs:
        if excluded in normalized_path.parts:
            raise SecurityError(f"Access denied to excluded directory: {excluded}")

    # Check file extension if restriction is enabled
    if config.security.allowed_extensions and path_obj.suffix.lower()[1:] not in config.security.allowed_extensions:
        raise SecurityError(f"File type not allowed: {path_obj.suffix}")
