"""combine values for build_compound_query."""

import pytest

from mcp_server_tree_sitter.tools.query_builder import build_compound_query


def test_build_compound_query_accepts_or_ignoring_case() -> None:
    """or, OR, and Or concatenate the patterns."""
    patterns = ["(identifier) @a", "(identifier) @b"]
    expected = "(identifier) @a\n(identifier) @b"

    assert build_compound_query("python", patterns, "or") == expected
    assert build_compound_query("python", patterns, "OR") == expected
    assert build_compound_query("python", patterns, "Or") == expected


@pytest.mark.parametrize("combine", ["and", "AND", "not"])
def test_build_compound_query_rejects_other_combine_values(combine: str) -> None:
    """Anything other than case-insensitive or is rejected."""
    with pytest.raises(ValueError, match="combine must be 'or'"):
        build_compound_query("python", ["(identifier) @a"], combine)
