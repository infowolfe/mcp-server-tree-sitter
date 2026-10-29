"""Tests for cache-specific configuration settings."""

import tempfile
import time
from pathlib import Path

import pytest

from mcp_server_tree_sitter.api import get_language_registry, get_project_registry, get_tree_cache
from tests.test_helpers import get_ast, register_project_tool, temp_config


@pytest.fixture
def test_project():
    """Create a temporary test project with sample files."""
    with tempfile.TemporaryDirectory() as temp_dir:
        project_path = Path(temp_dir)

        # A marker keeps this directory as the project root. Without one,
        # discovery walks up to a parent that has its own marker.
        (project_path / "pyproject.toml").write_text("")

        # Create multiple files to test cache capacity
        for i in range(10):
            test_file = project_path / f"file{i}.py"
            with open(test_file, "w") as f:
                # Make each file unique and sizeable
                f.write(f"# File {i}\n")
                f.write(f"def function{i}():\n")
                f.write(f"    print('This is function {i}')\n\n")
                # Add more content to make files reasonably sized
                f.writelines(f"    # Comment line {j} to add size\n" for j in range(20))

        # Register the project
        project_name = "cache_test_project"
        try:
            register_project_tool(path=str(project_path), name=project_name)
        except Exception:
            # If registration fails, try with a more unique name
            import time

            project_name = f"cache_test_project_{int(time.time())}"
            register_project_tool(path=str(project_path), name=project_name)

        yield {"name": project_name, "path": str(project_path)}


def test_cache_ttl_setting(test_project):
    """Test that cache.ttl_seconds controls cache entry lifetime."""
    # Clear cache to start fresh
    tree_cache = get_tree_cache()
    tree_cache.invalidate()

    # Set a very short TTL (1 second)
    with temp_config(**{"cache.ttl_seconds": 1, "cache.enabled": True}):
        # Parse a file
        file_path = "file0.py"
        get_ast(project=test_project["name"], path=file_path)

        # Verify it's in the cache
        project_registry = get_project_registry()
        project = project_registry.get_project(test_project["name"])
        abs_path = project.get_file_path(file_path)
        language_registry = get_language_registry()
        language = language_registry.language_for_file(file_path)

        # Check cache directly
        tree_cache = get_tree_cache()
        cached_before = tree_cache.get(abs_path, language)
        assert cached_before is not None, "Entry should be in cache initially"

        # Wait for TTL to expire
        time.sleep(1.5)

        # Check if entry was removed after TTL expiration
        tree_cache = get_tree_cache()
        cached_after = tree_cache.get(abs_path, language)
        assert cached_after is None, "Entry should be removed after TTL"
