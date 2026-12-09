"""API functions for accessing container dependencies.

This module provides function-based access to dependencies managed by the
container, helping to break circular import chains and simplify access.
"""

import logging
from typing import Any

from .di import get_container
from .exceptions import ProjectError

logger = logging.getLogger(__name__)


def get_project_registry() -> Any:
    """Get the project registry."""
    return get_container().project_registry


def get_language_registry() -> Any:
    """Get the language registry."""
    return get_container().language_registry


def get_tree_cache() -> Any:
    """Get the tree cache."""
    return get_container().tree_cache


def get_config() -> Any:
    """Get the current configuration."""
    return get_container().get_config()


def get_config_manager() -> Any:
    """Get the configuration manager."""
    return get_container().config_manager


def register_project(path: str, name: str | None = None, description: str | None = None) -> dict[str, Any]:
    """Register a project."""
    project_registry = get_project_registry()
    language_registry = get_language_registry()

    try:
        # Register project
        project = project_registry.register_project(name or path, path, description)

        # Scan for languages
        project.scan_files(language_registry)

        project_dict = project.to_dict()
        # Add type annotations
        result: dict[str, Any] = {
            "name": project_dict["name"],
            "root_path": project_dict["root_path"],
            "description": project_dict["description"],
            "languages": project_dict["languages"],
            "last_scan_time": project_dict["last_scan_time"],
        }
        return result
    except Exception as e:
        raise ProjectError(f"Failed to register project: {e}") from e


def list_projects() -> list[dict[str, Any]]:
    """List all registered projects."""
    return [
        {
            "name": project["name"],
            "root_path": project["root_path"],
            "description": project["description"],
            "languages": project["languages"],
            "last_scan_time": project["last_scan_time"],
        }
        for project in get_project_registry().list_projects()
    ]


def remove_project(name: str) -> dict[str, str]:
    """Remove a registered project."""
    get_project_registry().remove_project(name)
    return {"status": "success", "message": f"Project '{name}' removed"}


def clear_cache_for(
    registry: Any,
    tree_cache: Any,
    content_cache: Any,
    project: str | None = None,
    file_path: str | None = None,
) -> dict[str, str]:
    """Clear cached parses and content-cache state.

    A file drops that file's stat note and every tree entry whose key
    contains that path string. A project drops trees and stat notes under
    that project's resolved root and leaves result files. No arguments
    drops every tree, every note, and the result files.
    """
    if project and file_path:
        project_obj = registry.get_project(project)
        abs_path = project_obj.get_file_path(file_path)
        tree_cache.invalidate(abs_path)
        content_cache.invalidate(abs_path)
        return {"status": "success", "message": f"Cache cleared for {file_path} in {project}"}
    if project:
        project_obj = registry.get_project(project)
        tree_cache.invalidate_project(project_obj.root_path)
        content_cache.invalidate_project(project_obj.root_path)
        return {"status": "success", "message": f"Cache cleared for project {project}"}
    tree_cache.invalidate()
    content_cache.invalidate()
    return {"status": "success", "message": "Cache cleared"}


def clear_cache(project: str | None = None, file_path: str | None = None) -> dict[str, str]:
    """Clear cached parses and content-cache state.

    A file drops that file's stat note and every tree entry whose key
    contains that path string. A project drops trees and stat notes under
    that project's resolved root and leaves result files. No arguments
    drops every tree, every note, and the result files.
    """
    return clear_cache_for(
        get_project_registry(),
        get_tree_cache(),
        get_container().content_cache,
        project,
        file_path,
    )
