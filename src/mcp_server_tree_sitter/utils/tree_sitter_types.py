"""Type handling utilities for tree-sitter.

This module provides type definitions and safety wrappers for
the tree-sitter library to ensure type safety with or without
the library installed.
"""

from typing import TYPE_CHECKING, Any, TypeVar, cast

# Type variables for type safety
T = TypeVar("T")

# The type checker must see these names as classes. A try/except assignment
# makes them variables, which cannot appear in annotations.
if TYPE_CHECKING:
    from tree_sitter import Language, Node, Parser, Tree, TreeCursor
else:
    try:
        from tree_sitter import Language, Node, Parser, Tree, TreeCursor

        HAS_TREE_SITTER = True
    except ImportError:
        HAS_TREE_SITTER = False

        class Language:
            """Dummy implementation when tree-sitter is not available."""

            def __init__(self, *_args: Any, **_kwargs: Any) -> None:
                self.query_string = ""

            def query(self, query_string: str) -> Any:
                """Dummy query method."""
                self.query_string = query_string
                return None

        class Parser:
            """Dummy implementation when tree-sitter is not available."""

            def __init__(self, *_args: Any, **_kwargs: Any) -> None:
                self.bytes_input = b""

            def set_language(self, language: Any) -> None:
                """Dummy set_language method."""

            def language(self, language: Any) -> None:
                """Dummy language method (alternative to set_language)."""

            def parse(self, bytes_input: bytes) -> Any:
                """Dummy parse method."""
                self.bytes_input = bytes_input
                return None

        class Node:
            """Dummy implementation when tree-sitter is not available."""

            @property
            def children(self) -> list[Any]:
                """Child nodes."""
                return []

            @property
            def named_children(self) -> list[Any]:
                """Named child nodes."""
                return []

            @property
            def child_count(self) -> int:
                """Number of children."""
                return 0

            @property
            def named_child_count(self) -> int:
                """Number of named children."""
                return 0

            @property
            def start_point(self) -> tuple[int, int]:
                """Start row and column."""
                return (0, 0)

            @property
            def end_point(self) -> tuple[int, int]:
                """End row and column."""
                return (0, 0)

            @property
            def start_byte(self) -> int:
                """Start byte offset."""
                return 0

            @property
            def end_byte(self) -> int:
                """End byte offset."""
                return 0

            @property
            def type(self) -> str:
                """Node type."""
                return ""

            @property
            def is_named(self) -> bool:
                """Whether the node is named."""
                return False

            @property
            def has_error(self) -> bool:
                """Whether this node or a descendant is an error or missing."""
                return False

            @property
            def parent(self) -> Any:
                """Parent node."""
                return None

            @property
            def children_by_field_name(self) -> dict[str, list[Any]]:
                """Children grouped by field name."""
                return {}

            def walk(self) -> Any:
                """Return a cursor at this node."""
                return TreeCursor()

        class TreeCursor:
            """Dummy implementation when tree-sitter is not available."""

            @property
            def node(self) -> Any:
                """Node under the cursor."""
                return Node()

            def goto_first_child(self) -> bool:
                return False

            def goto_next_sibling(self) -> bool:
                return False

            def goto_parent(self) -> bool:
                return False

        class Tree:
            """Dummy implementation when tree-sitter is not available."""

            @property
            def root_node(self) -> Any:
                """Root node."""
                return Node()


# Helper function to safely cast to tree-sitter types
def ensure_language(obj: Any) -> "Language":
    """Safely cast to Language type."""
    return cast("Language", obj)


def ensure_parser(obj: Any) -> "Parser":
    """Safely cast to Parser type."""
    return cast("Parser", obj)


def ensure_tree(obj: Any) -> "Tree":
    """Safely cast to Tree type."""
    return cast("Tree", obj)


def ensure_node(obj: Any) -> "Node":
    """Safely cast to Node type."""
    return cast("Node", obj)


def ensure_cursor(obj: Any) -> "TreeCursor":
    """Safely cast to TreeCursor type."""
    return cast("TreeCursor", obj)
