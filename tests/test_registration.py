"""Tests for the tools.registration module."""

from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest
from mcp.server.fastmcp.utilities.context_injection import find_context_parameter

from mcp_server_tree_sitter.cache.parser_cache import TreeCache
from mcp_server_tree_sitter.config import ConfigurationManager, ServerConfig
from mcp_server_tree_sitter.di import DependencyContainer, get_container
from mcp_server_tree_sitter.exceptions import SecurityError
from mcp_server_tree_sitter.language.registry import LanguageRegistry
from mcp_server_tree_sitter.models.project import Project, ProjectRegistry
from mcp_server_tree_sitter.tools.registration import _register_prompts, register_tools


class MockMCPServer:
    """Mock MCP server for testing tool registration."""

    def __init__(self):
        self.tools = {}
        self.prompts = {}

    def tool(self):
        """Mock tool decorator."""

        def decorator(func):
            self.tools[func.__name__] = func
            return func

        return decorator

    def prompt(self):
        """Mock prompt decorator."""

        def decorator(func):
            self.prompts[func.__name__] = func
            return func

        return decorator


@pytest.fixture
def mock_mcp_server():
    """Fixture to create a mock MCP server."""
    return MockMCPServer()


@pytest.fixture
def mock_container():
    """Fixture to create a mock dependency container."""
    container = MagicMock(spec=DependencyContainer)
    container.config_manager = MagicMock(spec=ConfigurationManager)
    container.project_registry = MagicMock(spec=ProjectRegistry)
    container.language_registry = MagicMock(spec=LanguageRegistry)
    container.tree_cache = MagicMock(spec=TreeCache)
    container.content_cache = MagicMock()

    # Set up config
    mock_config = MagicMock(spec=ServerConfig)
    mock_config.security = MagicMock()
    mock_config.security.max_file_size_mb = 5
    mock_config.cache = MagicMock()
    mock_config.cache.enabled = True
    mock_config.language = MagicMock()
    mock_config.language.default_max_depth = 5
    mock_config.log_level = "INFO"
    container.config_manager.get_config.return_value = mock_config

    return container


def test_register_tools_registers_all_tools(mock_mcp_server, mock_container):
    """Test that register_tools registers all the expected tools."""
    # Call the function
    register_tools(mock_mcp_server, mock_container)

    # Verify all expected tools are registered
    expected_tools = [
        "configure",
        "register_project_tool",
        "list_projects_tool",
        "remove_project_tool",
        "list_languages",
        "check_language_available",
        "list_files",
        "get_file",
        "get_file_metadata",
        "get_ast",
        "get_node_at_position",
        "get_enclosing_scope",
        "find_text",
        "run_query",
        "get_query_template_tool",
        "list_query_templates_tool",
        "build_query",
        "adapt_query",
        "get_node_types",
        "get_symbols",
        "analyze_project",
        "get_dependencies",
        "analyze_complexity",
        "find_similar_code",
        "find_usage",
        "clear_cache",
    ]

    for tool_name in expected_tools:
        assert tool_name in mock_mcp_server.tools, f"Tool {tool_name} was not registered"


def test_register_prompts_registers_all_prompts(mock_mcp_server, mock_container):
    """Test that _register_prompts registers all the expected prompts."""
    # Call the function
    _register_prompts(mock_mcp_server, mock_container)

    # Verify all expected prompts are registered
    expected_prompts = [
        "code_review",
        "explain_code",
        "explain_tree_sitter_query",
        "suggest_improvements",
        "project_overview",
    ]

    for prompt_name in expected_prompts:
        assert prompt_name in mock_mcp_server.prompts, f"Prompt {prompt_name} was not registered"


@patch("mcp_server_tree_sitter.tools.analysis.extract_symbols")
def test_get_symbols_tool_calls_extract_symbols(mock_extract_symbols, mock_mcp_server, mock_container):
    """Test that the get_symbols tool correctly calls extract_symbols."""
    # Setup
    register_tools(mock_mcp_server, mock_container)
    mock_extract_symbols.return_value = {"functions": [], "classes": []}

    # Call the tool and discard result
    mock_mcp_server.tools["get_symbols"](project="test_project", file_path="test.py")

    # Verify extract_symbols was called with correct parameters
    mock_extract_symbols.assert_called_once()
    args, _ = mock_extract_symbols.call_args
    assert args[0] == mock_container.project_registry.get_project.return_value
    assert args[1] == "test.py"
    assert args[2] == mock_container.language_registry


@patch("mcp_server_tree_sitter.tools.search.query_code")
def test_run_query_tool_calls_query_code(mock_query_code, mock_mcp_server, mock_container):
    """Test that the run_query tool correctly calls query_code."""
    # Setup
    register_tools(mock_mcp_server, mock_container)
    mock_query_code.return_value = []

    # Call the tool and discard result
    mock_mcp_server.tools["run_query"](
        project="test_project", query="test query", file_path="test.py", language="python"
    )

    # Verify query_code was called with correct parameters
    mock_query_code.assert_called_once()
    args, _ = mock_query_code.call_args
    assert args[0] == mock_container.project_registry.get_project.return_value
    assert args[1] == "test query"
    assert args[2] == mock_container.language_registry
    assert args[3] == mock_container.tree_cache
    assert args[4] == "test.py"
    assert args[5] == "python"


def test_configure_tool_updates_config(mock_mcp_server, mock_container):
    """Test that the configure tool updates the configuration correctly."""
    # Setup
    register_tools(mock_mcp_server, mock_container)

    # Call the tool and discard result
    mock_mcp_server.tools["configure"](cache_enabled=False, max_file_size_mb=10, log_level="DEBUG")

    # Verify the config manager was updated
    mock_container.config_manager.update_value.assert_any_call("cache.enabled", False)
    mock_container.config_manager.update_value.assert_any_call("security.max_file_size_mb", 10)
    mock_container.config_manager.update_value.assert_any_call("log_level", "DEBUG")
    mock_container.tree_cache.set_enabled.assert_called_with(False)
    mock_container.content_cache.set_enabled.assert_called_with(False)


def test_clear_cache_tool_drops_content_cache(mock_mcp_server, mock_container):
    """A full clear drops parse trees and shared content-cache results."""
    register_tools(mock_mcp_server, mock_container)

    result = mock_mcp_server.tools["clear_cache"]()

    mock_container.tree_cache.invalidate.assert_called_once_with()
    mock_container.content_cache.invalidate.assert_called_once_with()
    assert result == {"status": "success", "message": "All caches cleared"}


def test_clear_cache_tool_for_file_drops_that_note(mock_mcp_server, mock_container):
    """A file clear drops that file's parse trees and stat note."""
    register_tools(mock_mcp_server, mock_container)
    mock_project = mock_container.project_registry.get_project.return_value
    mock_project.get_file_path.return_value = "/abs/file.py"

    result = mock_mcp_server.tools["clear_cache"](project="test_project", file_path="file.py")

    mock_container.tree_cache.invalidate.assert_called_once_with("/abs/file.py")
    mock_container.content_cache.invalidate.assert_called_once_with("/abs/file.py")
    assert result["status"] == "success"
    assert "file.py" in result["message"]


@patch("mcp_server_tree_sitter.tools.file_operations.list_project_files")
def test_list_files_tool_calls_list_project_files(mock_list_files, mock_mcp_server, mock_container):
    """Test that the list_files tool correctly calls list_project_files."""
    # Setup
    register_tools(mock_mcp_server, mock_container)
    mock_list_files.return_value = ["file1.py", "file2.py"]

    # Call the tool and discard result
    mock_mcp_server.tools["list_files"](project="test_project", pattern="**/*.py")

    # Verify list_project_files was called with correct parameters
    mock_list_files.assert_called_once()
    args, _ = mock_list_files.call_args
    assert args[0] == mock_container.project_registry.get_project.return_value
    assert args[1] == "**/*.py"


@patch("mcp_server_tree_sitter.tools.ast_operations.get_file_ast")
def test_get_ast_tool_calls_get_file_ast(mock_get_ast, mock_mcp_server, mock_container):
    """Test that the get_ast tool correctly calls get_file_ast."""
    # Setup
    register_tools(mock_mcp_server, mock_container)
    mock_get_ast.return_value = {"tree": {}, "file": "test.py", "language": "python"}

    # Call the tool and discard result
    mock_mcp_server.tools["get_ast"](project="test_project", path="test.py", max_depth=3)

    # Verify get_file_ast was called with correct parameters
    mock_get_ast.assert_called_once()
    args, kwargs = mock_get_ast.call_args
    assert args[0] == mock_container.project_registry.get_project.return_value
    assert args[1] == "test.py"
    assert args[2] == mock_container.language_registry
    assert args[3] == mock_container.tree_cache
    assert kwargs["max_depth"] == 3


def test_get_ast_keeps_an_explicit_depth_of_zero(mock_mcp_server, mock_container, tmp_path: Path) -> None:
    """max_depth 0 is the root. It must not be replaced by the configured default."""
    (tmp_path / "a.py").write_text("x = 1\n")
    container = get_container()
    mock_container.project_registry.get_project.return_value = Project("depth0", tmp_path)
    mock_container.language_registry = container.language_registry
    mock_container.tree_cache = container.tree_cache
    register_tools(mock_mcp_server, mock_container)

    root_only = mock_mcp_server.tools["get_ast"]("depth0", "a.py", max_depth=0)
    assert root_only["tree"]["children"] == []

    with_default = mock_mcp_server.tools["get_ast"]("depth0", "a.py")
    assert with_default["tree"]["children"]


def test_get_node_at_position_validates_file_access(
    mock_mcp_server, mock_container, tmp_path: Path, monkeypatch
) -> None:
    """parse_file is not reached when access to the file is denied."""
    (tmp_path / "a.py").write_text("x = 1\n")
    container = get_container()
    mock_container.project_registry.get_project.return_value = Project("guarded", tmp_path)
    mock_container.language_registry = container.language_registry
    mock_container.tree_cache = container.tree_cache
    register_tools(mock_mcp_server, mock_container)

    def deny(path, root):
        raise SecurityError("denied")

    monkeypatch.setattr("mcp_server_tree_sitter.tools.registration.validate_file_access", deny)
    with pytest.raises(SecurityError, match="denied"):
        mock_mcp_server.tools["get_node_at_position"]("guarded", "a.py", 0, 0)


def test_analyze_project_annotation_is_context(mock_mcp_server, mock_container) -> None:
    """FastMCP injects Context only when the parameter annotation is Context."""
    register_tools(mock_mcp_server, mock_container)
    assert find_context_parameter(mock_mcp_server.tools["analyze_project"]) == "ctx"
