"""Code analysis tools using tree-sitter."""

import logging
import os
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, cast

from tree_sitter_language_pack import ProcessConfig, process

from ..exceptions import SecurityError
from ..language.query_templates import get_query_template
from ..utils.context import MCPContext
from ..utils.file_io import read_binary_file
from ..utils.files import iter_files
from ..utils.security import validate_file_access
from ..utils.tree_sitter_helpers import (
    create_parser,
    create_query,
    ensure_language,
    ensure_node,
    get_node_text,
    iter_captures,
    parse_source,
    parse_with_cached_tree,
    query_captures,
)

logger = logging.getLogger(__name__)

_FALLBACK_SYMBOL_TYPES = ["functions", "classes", "imports"]

_DEFAULT_SYMBOL_TYPES: dict[str, list[str]] = {
    "rust": ["functions", "structs", "imports"],
    "go": ["functions", "structs", "imports"],
    "c": ["functions", "structs", "imports"],
    "cpp": ["functions", "classes", "structs", "imports"],
    "typescript": ["functions", "classes", "interfaces", "imports"],
    "tsx": ["functions", "classes", "interfaces", "imports", "jsx"],
    "css": ["rules", "classes"],
    "css_modules": ["classes"],
    "scss": ["rules", "variables"],
    "scss_modules": ["rules", "variables"],
    "swift": ["functions", "classes", "structs", "imports"],
    "java": ["functions", "classes", "interfaces", "imports"],
    "csharp": ["methods", "classes", "properties", "interfaces", "using"],
    "kotlin": ["functions", "classes", "interfaces", "imports"],
    "dart": ["functions", "classes", "mixins", "enums", "imports"],
    "julia": ["functions", "modules", "structs", "imports"],
    "apl": ["functions", "namespaces", "variables", "imports"],
    "clojure": ["functions", "namespaces", "imports", "macros", "protocols"],
}

# A shared case, default, or wildcard node scores one higher than Go.
# Go's default_case is a separate type and is omitted. Do not strip default by text.
# css binary_query is not only @supports. `@media a and b` counts 1.
# Plain `@media screen` and plain `@supports (display: grid)` have none.
_COMPLEXITY_NODES: dict[str, list[str]] = {
    "python": [
        "if_statement",
        "for_statement",
        "while_statement",
        "elif_clause",
        "except_clause",
        "case_clause",
        "conditional_expression",
        "boolean_operator",
        "if_clause",
        "for_in_clause",
    ],
    "javascript": [
        "if_statement",
        "for_statement",
        "while_statement",
        "for_in_statement",
        "catch_clause",
        "switch_case",
        "ternary_expression",
        "&&",
        "||",
        "do_statement",
    ],
    "typescript": [
        "if_statement",
        "for_statement",
        "for_in_statement",
        "while_statement",
        "catch_clause",
        "switch_case",
        "ternary_expression",
        "&&",
        "||",
        "do_statement",
    ],
    "tsx": [
        "if_statement",
        "for_statement",
        "for_in_statement",
        "while_statement",
        "catch_clause",
        "switch_case",
        "ternary_expression",
        "&&",
        "||",
        "do_statement",
    ],
    "go": [
        "if_statement",
        "for_statement",
        "expression_case",
        "type_case",
        "communication_case",
        "&&",
        "||",
    ],
    "rust": [
        "if_expression",
        "while_expression",
        "for_expression",
        "loop_expression",
        "match_arm",
        "&&",
        "||",
    ],
    "c": [
        "if_statement",
        "for_statement",
        "while_statement",
        "do_statement",
        "case_statement",
        "conditional_expression",
        "&&",
        "||",
        "seh_except_clause",
    ],
    "cpp": [
        "if_statement",
        "for_statement",
        "for_range_loop",
        "while_statement",
        "do_statement",
        "case_statement",
        "catch_clause",
        "conditional_expression",
        "seh_except_clause",
    ],
    "csharp": [
        "if_statement",
        "for_statement",
        "foreach_statement",
        "while_statement",
        "do_statement",
        "catch_clause",
        "catch_filter_clause",
        "switch_section",
        "switch_expression_arm",
        "when_clause",
        "conditional_expression",
        "&&",
        "||",
        "and_pattern",
        "or_pattern",
    ],
    "java": [
        "if_statement",
        "for_statement",
        "enhanced_for_statement",
        "while_statement",
        "do_statement",
        "catch_clause",
        "ternary_expression",
        "switch_label",
        "guard",
        "&&",
        "||",
    ],
    "kotlin": [
        "if_expression",
        "for_statement",
        "while_statement",
        "do_while_statement",
        "catch_block",
        "when_entry",
        "guard_condition",
        "conjunction_expression",
        "disjunction_expression",
    ],
    "swift": [
        "if_statement",
        "guard_statement",
        "for_statement",
        "while_statement",
        "repeat_while_statement",
        "switch_entry",
        "catch_block",
        "ternary_expression",
        "conjunction_expression",
        "disjunction_expression",
    ],
    "dart": [
        "if_statement",
        "for_statement",
        "while_statement",
        "do_statement",
        "catch_clause",
        "conditional_expression",
        "if_null_expression",
        "if_element",
        "for_element",
        "logical_and_expression",
        "logical_or_expression",
        "switch_statement_case",
        "switch_expression_case",
    ],
    "julia": [
        "if_statement",
        "elseif_clause",
        "for_statement",
        "while_statement",
        "catch_clause",
        "ternary_expression",
        "for_clause",
        "if_clause",
    ],
    "css": [
        "supports_statement",
        "binary_query",
    ],
    "css_modules": [
        "supports_statement",
        "binary_query",
    ],
    "scss": [
        "if_statement",
        "else_if_clause",
        "for_statement",
        "while_statement",
        "supports_statement",
        "binary_query",
    ],
    "scss_modules": [
        "if_statement",
        "else_if_clause",
        "for_statement",
        "while_statement",
        "supports_statement",
        "binary_query",
    ],
}
_ROUTINE_NODES: dict[str, list[str]] = {
    "python": ["function_definition", "lambda"],
    "javascript": ["function_declaration", "arrow_function", "method_definition"],
    "typescript": ["function_declaration", "arrow_function", "method_definition"],
    "tsx": ["function_declaration", "arrow_function", "method_definition"],
    "java": ["method_declaration"],
    "csharp": ["method_declaration"],
    "go": ["function_declaration", "method_declaration"],
    "rust": ["function_item", "closure_expression"],
    "c": ["function_definition"],
    "cpp": ["function_definition", "lambda_expression"],
    "kotlin": ["function_declaration"],
    "swift": ["function_declaration"],
    "julia": ["function_definition"],
    "dart": ["function_body", "function_expression"],
}


def _disk_cache() -> Any:
    from ..di import get_container

    return get_container().content_cache


def _tree_for_bytes(file_path: Any, language: str, source_bytes: bytes) -> Any | None:
    """Return a cached tree only when it was parsed from these exact bytes."""
    from ..di import get_container

    cached = get_container().tree_cache.get(file_path, language)
    if cached is None:
        return None
    tree, stored = cached
    if stored != source_bytes:
        return None
    return tree


def _cache_identity(language: str, language_registry: Any, *parts: str) -> str:
    prefer = bool(getattr(language_registry, "prefer_installed_grammars", False))
    material = [language, f"prefer_installed={int(prefer)}", *parts]
    return "\0".join(material)


def _symbol_identity(
    language: str,
    language_registry: Any,
    symbol_types: list[str],
    exclude_class_methods: bool,
    queries: dict[str, str],
) -> str:
    material = [
        ",".join(sorted(symbol_types)),
        # Token misses an old inclusive-row result. Do not collapse it back to exclude_methods.
        "exclude_methods:span_exclusive" if exclude_class_methods else "keep_methods",
    ]
    for name in sorted(queries):
        material.append(name)
        material.append(queries[name])
    return _cache_identity(language, language_registry, *material)


def _dependency_identity(language: str, language_registry: Any, query_string: str) -> str:
    return _cache_identity(language, language_registry, query_string)


def _nodes_named(matches: Any, capture_name: str) -> list[Any]:
    """Return nodes for one capture. A dict of captures is not a list of matches."""
    return [node for node, name in iter_captures(matches) if name == capture_name and node is not None]


def _complexity_identity(language: str, language_registry: Any) -> str:
    nodes = ",".join(_COMPLEXITY_NODES.get(language, []))
    routines = ",".join(_ROUTINE_NODES.get(language, []))
    return _cache_identity(
        language,
        language_registry,
        "decision-nodes",
        nodes,
        "routine-nodes",
        routines,
        language_registry.grammar_id(language),
    )


def extract_symbols(
    project: Any,
    file_path: str,
    language_registry: Any,
    symbol_types: list[str] | None = None,
    exclude_class_methods: bool = False,
    source_bytes: bytes | None = None,
    tree: Any | None = None,
) -> dict[str, list[dict[str, Any]]]:
    """Extract symbols (functions, classes, etc) from a file.

    Args:
        project: Project object
        file_path: Path to the file relative to project root
        language_registry: Language registry object
        symbol_types: Types of symbols to extract (functions, classes, imports, etc.)
        exclude_class_methods: Whether to exclude methods from function count
        source_bytes: Bytes to analyze. When set, the path is not read again.
        tree: Parse of ``source_bytes``. When set, those bytes are not parsed again.

    Returns:
        Dictionary of symbols by type
    """
    abs_path = project.get_file_path(file_path)

    try:
        validate_file_access(abs_path, project.root_path)
    except SecurityError as e:
        raise SecurityError(f"Access denied: {e}") from e

    language = language_registry.language_for_file(file_path)
    if not language:
        raise ValueError(f"Could not detect language for {file_path}")

    # Default symbol types if not specified
    if symbol_types is None:
        symbol_types = list(_DEFAULT_SYMBOL_TYPES.get(language, _FALLBACK_SYMBOL_TYPES))

    # Get query templates for each symbol type
    queries = {}
    for symbol_type in symbol_types:
        template = get_query_template(language, symbol_type)
        if template:
            queries[symbol_type] = template

    if not queries:
        raise ValueError(f"No query templates available for {language} and {symbol_types}")

    identity = _symbol_identity(language, language_registry, symbol_types, exclude_class_methods, queries)
    cached = _disk_cache().get(abs_path, "symbols", language, identity, source_bytes)
    if cached is not None:
        return cast("dict[str, list[dict[str, Any]]]", cached)

    # Parse file and extract symbols
    try:
        # Get language object
        language_obj = language_registry.get_language(language)
        safe_lang = ensure_language(language_obj)

        if source_bytes is None:
            if tree is not None:
                raise ValueError("source_bytes is required when a tree is provided")
            tree, source_bytes = parse_with_cached_tree(abs_path, language, safe_lang)
        elif tree is None:
            tree = _tree_for_bytes(abs_path, language, source_bytes)
            if tree is None:
                tree = parse_source(source_bytes, create_parser(safe_lang))

        # Execute queries
        symbols: dict[str, list[dict[str, Any]]] = {}
        # Track class ranges to identify methods
        class_ranges: list[tuple[tuple[int, int], tuple[int, int]]] = []

        # Process classes first if we need to filter out class methods
        if exclude_class_methods and "classes" in queries:
            if "classes" not in symbols:
                symbols["classes"] = []

            class_query = create_query(safe_lang, queries["classes"])
            class_matches = query_captures(class_query, tree.root_node)

            # Process class locations to identify their boundaries
            process_symbol_matches(class_matches, "classes", symbols, source_bytes)

            # The stored class symbol is the name. The class node's span is the
            # range that contains its methods. The end point is exclusive, so a
            # top-level function on that point is kept.
            class_nodes = _nodes_named(class_matches, "class.def")
            if not class_nodes:
                class_nodes = _nodes_named(class_matches, "class.body")
            class_ranges.extend(
                (
                    (node.start_point[0], node.start_point[1]),
                    (node.end_point[0], node.end_point[1]),
                )
                for node in class_nodes
            )

        # Now process all symbol types
        for symbol_type, query_string in queries.items():
            # Classes were already recorded from the class node above.
            if symbol_type == "classes" and exclude_class_methods:
                continue

            if symbol_type not in symbols:
                symbols[symbol_type] = []

            query = create_query(safe_lang, query_string)
            matches = query_captures(query, tree.root_node)

            process_symbol_matches(
                matches,
                symbol_type,
                symbols,
                source_bytes,
                (class_ranges if exclude_class_methods and symbol_type == "functions" else None),
            )

        _disk_cache().put(source_bytes, "symbols", language, identity, symbols)
        return symbols

    except Exception as e:
        raise ValueError(f"Error extracting symbols from {file_path}: {e}") from e


def process_symbol_matches(
    matches: Any,
    symbol_type: str,
    symbols_dict: dict[str, list[dict[str, Any]]],
    source_bytes: bytes,
    class_ranges: list[tuple[tuple[int, int], tuple[int, int]]] | None = None,
) -> None:
    """Process matches from a query and extract symbols.

    Args:
        matches: Query matches result
        symbol_type: Type of symbol being processed
        symbols_dict: Dictionary to store extracted symbols
        source_bytes: Source file bytes
        class_ranges: Optional list of class ranges to filter out class methods
    """

    # Helper function to check if a node is inside a class
    def is_inside_class(point: tuple[int, int]) -> bool:
        if not class_ranges:
            return False
        return any(start <= point < end for start, end in class_ranges)

    # Track functions that should be filtered out (methods inside classes)
    filtered_methods: list[int] = []

    # Helper function to process a single node into a symbol
    def process_node(node: Any, capture_name: str) -> None:
        safe_node = ensure_node(node)

        # Skip methods inside classes if processing functions with class ranges
        if class_ranges is not None and is_inside_class((safe_node.start_point[0], safe_node.start_point[1])):
            filtered_methods.append(safe_node.start_point[0])
            return

        # Special handling for imports
        if symbol_type == "imports":
            # For imports, accept more capture types (.module, .from, .item, .alias, etc.)
            if not (capture_name.startswith("import.") or capture_name == "import"):
                return

            # For aliased imports, we want to include both the original name and the alias
            if capture_name == "import.alias":
                # This is an alias in an import statement like "from datetime import datetime as dt"
                # Get the module and item information
                module_name = None
                item_name = None

                # Get the parent import_from_statement node
                if safe_node.parent and safe_node.parent.parent:
                    import_node = safe_node.parent.parent
                    for child in import_node.children:
                        if child.type == "dotted_name":
                            # First dotted_name is usually the module
                            if module_name is None:
                                module_name = get_node_text(child, source_bytes, decode=True)
                            # Look for the imported item
                            elif item_name is None and safe_node.parent and safe_node.parent.children:
                                for item_child in safe_node.parent.children:
                                    if item_child.type == "dotted_name":
                                        item_name = get_node_text(item_child, source_bytes, decode=True)
                                        break

                # Create a descriptive name for the aliased import
                text = get_node_text(safe_node, source_bytes, decode=True)
                alias_text = text
                if module_name and item_name:
                    # Handle both str and bytes cases
                    if isinstance(module_name, bytes) or isinstance(item_name, bytes) or isinstance(alias_text, bytes):
                        module_name_str = module_name.decode("utf-8") if isinstance(module_name, bytes) else module_name
                        item_name_str = item_name.decode("utf-8") if isinstance(item_name, bytes) else item_name
                        alias_text_str = alias_text.decode("utf-8") if isinstance(alias_text, bytes) else alias_text
                        text = f"{module_name_str}.{item_name_str} as {alias_text_str}"
                    else:
                        text = f"{module_name}.{item_name} as {alias_text}"
                elif module_name:
                    # Handle both str and bytes cases
                    if isinstance(module_name, bytes) or isinstance(alias_text, bytes):
                        module_name_str = module_name.decode("utf-8") if isinstance(module_name, bytes) else module_name
                        alias_text_str = alias_text.decode("utf-8") if isinstance(alias_text, bytes) else alias_text
                        text = f"{module_name_str} as {alias_text_str}"
                    else:
                        text = f"{module_name} as {alias_text}"
        # A symbol name is the .name capture. The symbol type itself
        # (for example "functions") names the whole matched node.
        elif not capture_name.endswith(".name"):
            return

        text = get_node_text(safe_node, source_bytes, decode=True)

        symbol = {
            "name": text,
            "type": symbol_type,
            "location": {
                "start": {
                    "row": safe_node.start_point[0],
                    "column": safe_node.start_point[1],
                },
                "end": {
                    "row": safe_node.end_point[0],
                    "column": safe_node.end_point[1],
                },
            },
        }

        # Add to symbols list
        symbols_dict[symbol_type].append(symbol)

    for node, capture_name in iter_captures(matches):
        process_node(node, capture_name)


async def analyze_project_structure(
    project: Any, language_registry: Any, scan_depth: int = 3, mcp_ctx: Any | None = None
) -> dict[str, Any]:
    """Analyze the overall structure of a project.

    Args:
        project: Project object
        language_registry: Language registry object
        scan_depth: Depth to scan for detailed analysis (higher is slower)
        mcp_ctx: Optional MCP context for progress reporting

    Returns:
        Project structure analysis
    """
    root = project.root_path

    # Create context for progress reporting
    ctx = MCPContext(mcp_ctx)

    async with ctx.progress_scope(100, "Analyzing project structure") as progress:
        # Update language information (5%)
        project.scan_files(language_registry)
        await progress.update(5)

    # Count files by language
    languages = project.languages

    # Find potential entry points based on common patterns
    entry_points = []
    entry_patterns = {
        "python": ["__main__.py", "main.py", "app.py", "run.py", "manage.py"],
        "javascript": ["index.js", "app.js", "main.js", "server.js"],
        "typescript": ["index.ts", "app.ts", "main.ts", "server.ts"],
        "go": ["main.go"],
        "rust": ["main.rs"],
        "java": ["Main.java", "App.java"],
    }

    for language, patterns in entry_patterns.items():
        if language in languages:
            for pattern in patterns:
                # Look for pattern in root and src directories
                for entry_path in ["", "src/", "lib/"]:
                    candidate = root / entry_path / pattern
                    if candidate.is_file():
                        rel_path = str(candidate.relative_to(root))
                        entry_points.append(
                            {
                                "path": rel_path,
                                "language": language,
                            }
                        )

    # Look for build configuration files
    build_files = []
    build_patterns = {
        "python": [
            "setup.py",
            "pyproject.toml",
            "requirements.txt",
            "Pipfile",
            "environment.yml",
        ],
        "javascript": ["package.json", "yarn.lock", "npm-shrinkwrap.json"],
        "typescript": ["tsconfig.json"],
        "go": ["go.mod", "go.sum"],
        "rust": ["Cargo.toml", "Cargo.lock"],
        "java": ["pom.xml", "build.gradle", "build.gradle.kts"],
        "generic": ["Makefile", "CMakeLists.txt", "Dockerfile", "docker-compose.yml"],
    }

    for category, patterns in build_patterns.items():
        for pattern in patterns:
            candidate = root / pattern
            if candidate.is_file():
                rel_path = str(candidate.relative_to(root))
                build_files.append(
                    {
                        "path": rel_path,
                        "type": category,
                    }
                )

    # Analyze directory structure
    dir_counts: Counter[str] = Counter()
    file_counts: Counter[str] = Counter()

    from ..api import get_config

    config = get_config()
    for current_dir, dirs, files in os.walk(root):
        relative = Path(current_dir).relative_to(root)
        rel_dir = "" if relative == Path(".") else str(relative)

        # Skip hidden directories and common excludes. Config is read once, above the walk.
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in config.security.excluded_dirs]

        # Count directories
        dir_counts[rel_dir] = len(dirs)

        # Count files by extension
        for file in files:
            if file.startswith("."):
                continue

            ext = os.path.splitext(file)[1].lower()[1:]
            if ext:
                key = f"{rel_dir}/.{ext}" if rel_dir else f".{ext}"
                file_counts[key] += 1

    # Detailed analysis of key files if scan_depth > 0
    key_files_analysis = {}

    if scan_depth > 0:
        # Analyze a sample of files from each language
        for language in languages:
            extensions = language_registry.simple_extensions(language)

            if not extensions:
                continue

            sample_files = []
            patterns = [f"**/*.{ext}" for ext in extensions]
            for path in iter_files(
                root,
                patterns=patterns,
                max_depth=None,
                extensions=None,
                excluded_dirs=config.security.excluded_dirs,
                gitignore=config.security.respect_gitignore,
            ):
                sample_files.append(str(path.relative_to(root)))
                if len(sample_files) >= scan_depth:
                    break

            # Analyze sample files
            if sample_files:
                language_analysis = []

                for file_path in sample_files:
                    try:
                        symbols = extract_symbols(project, file_path, language_registry)

                        # Summarize symbols
                        symbol_counts = {
                            symbol_type: len(symbols_list) for symbol_type, symbols_list in symbols.items()
                        }

                        language_analysis.append(
                            {
                                "file": file_path,
                                "symbols": symbol_counts,
                            }
                        )
                    except Exception:
                        logger.debug("Skipping %s during project analysis", file_path, exc_info=True)
                        continue

                if language_analysis:
                    key_files_analysis[language] = language_analysis

    return {
        "name": project.name,
        "path": str(project.root_path),
        "languages": languages,
        "entry_points": entry_points,
        "build_files": build_files,
        "dir_counts": dict(dir_counts),
        "file_counts": dict(file_counts),
        "total_files": sum(languages.values()),
        "key_files_analysis": key_files_analysis,
    }


def find_dependencies(
    project: Any,
    file_path: str,
    language_registry: Any,
) -> dict[str, list[str]]:
    """Find dependencies of a file.

    Args:
        project: Project object
        file_path: Path to the file relative to project root
        language_registry: Language registry object

    Returns:
        Dictionary of dependencies (imports, includes, etc.)
    """
    abs_path = project.get_file_path(file_path)

    try:
        validate_file_access(abs_path, project.root_path)
    except SecurityError as e:
        raise SecurityError(f"Access denied: {e}") from e

    language = language_registry.language_for_file(file_path)
    if not language:
        raise ValueError(f"Could not detect language for {file_path}")

    # Get the appropriate query for imports
    query_string = get_query_template(language, "imports")
    if not query_string:
        raise ValueError(f"Import query not available for {language}")

    identity = _dependency_identity(language, language_registry, query_string)
    cached = _disk_cache().get(abs_path, "dependencies", language, identity)
    if cached is not None:
        return cast("dict[str, list[str]]", cached)

    # Parse file and extract imports
    try:
        # Get language object
        language_obj = language_registry.get_language(language)
        safe_lang = ensure_language(language_obj)

        # Parse with cached tree
        tree, source_bytes = parse_with_cached_tree(abs_path, language, safe_lang)

        # Execute query
        query = create_query(safe_lang, query_string)
        matches = query_captures(query, tree.root_node)

        # Organize imports by type
        imports: dict[str, list[str]] = defaultdict(list)
        # Track additional import information to handle aliased imports
        module_imports: set[str] = set()

        # Helper function to process an import node
        def process_import_node(node: Any, capture_name: str) -> None:
            safe_node = ensure_node(node)
            text = get_node_text(safe_node, source_bytes)

            # Determine the import category
            category = capture_name.split(".", 1)[1] if capture_name.startswith("import.") else "import"

            # Ensure we're adding a string to the list
            text_str = text.decode("utf-8") if isinstance(text, bytes) else text
            imports[category].append(text_str)

            # Add to module_imports for tracking all imported modules
            if category == "from":
                # Handle 'from X import Y' cases
                parts = text_str.split()

                if parts:
                    module_part = parts[0].strip()
                    module_imports.add(module_part)
            elif category == "module":
                # Handle 'import X' cases
                text_str = text_str.strip()
                module_imports.add(text_str)
            elif category == "alias":
                # Handle explicitly captured aliases from 'from X import Y as Z' cases
                # The module itself will be captured separately via the 'from' capture
                pass
            elif category == "item" and text:
                # For individual imported items, make sure to add the module name if it exists
                if hasattr(safe_node, "parent") and safe_node.parent:
                    parent_node = safe_node.parent  # The import_from_statement node
                    # Find the module_name node
                    for child in parent_node.children:
                        if (
                            hasattr(child, "type")
                            and child.type == "dotted_name"
                            and child != safe_node
                            and hasattr(child, "text")
                        ):
                            module_name_text = get_node_text(child, source_bytes)
                            module_name_str = (
                                module_name_text.decode("utf-8")
                                if isinstance(module_name_text, bytes)
                                else module_name_text
                            )
                            module_imports.add(module_name_str)
                            break

        for node, capture_name in iter_captures(matches):
            process_import_node(node, capture_name)

        # Add all detected modules to the result
        if module_imports:
            # Convert module_imports Set[str] to List[str]
            module_list = list(module_imports)
            imports["module"] = list(set(imports.get("module", []) + module_list))

        result = dict(imports)
        _disk_cache().put(source_bytes, "dependencies", language, identity, result)
        return result

    except Exception as e:
        raise ValueError(f"Error finding dependencies in {file_path}: {e}") from e


# StructureKind names from tree-sitter-language-pack. Not grammar node types.
_PACK_CLASS_KINDS = frozenset({"class", "struct", "interface", "trait", "enum"})
_PACK_METHOD_OWNERS = _PACK_CLASS_KINDS | {"impl"}


def _structure_kind(kind: object) -> str:
    return str(kind).lower()


def _count_pack_structure(items: list[Any], inside_type: bool = False) -> tuple[int, int]:
    """Count pack functions and types.

    A function the pack nested in a type or impl is a method. Kind names come
    from the pack's StructureKind, not from a grammar node-type list.
    """
    functions = 0
    types = 0
    for item in items:
        kind = _structure_kind(item.kind)
        if kind in _PACK_CLASS_KINDS:
            types += 1
        elif kind == "function" and not inside_type:
            functions += 1
        child_functions, child_types = _count_pack_structure(
            list(item.children),
            inside_type or kind in _PACK_METHOD_OWNERS,
        )
        functions += child_functions
        types += child_types
    return functions, types


def _walk_complexity(
    node: Any,
    decision_types: frozenset[str],
    routine_types: frozenset[str],
    nesting_depth: int,
    counters: list[int],
    scores: list[int],
) -> tuple[int, int]:
    """Count file decisions and cognitive cost, scoring the innermost routine."""
    safe_node = ensure_node(node)
    is_routine = safe_node.type in routine_types and safe_node.child_count > 0
    if is_routine:
        counters.append(0)
    is_decision = safe_node.type in decision_types
    decisions = 0
    cognitive = 0
    if is_decision:
        decisions = 1
        cognitive = 1 + nesting_depth
        if counters:
            counters[-1] += 1
    child_depth = nesting_depth + 1 if is_decision else nesting_depth
    for child in safe_node.children:
        child_decisions, child_cognitive = _walk_complexity(
            child,
            decision_types,
            routine_types,
            child_depth,
            counters,
            scores,
        )
        decisions += child_decisions
        cognitive += child_cognitive
    if is_routine:
        scores.append(1 + counters.pop())
    return decisions, cognitive


def analyze_code_complexity(
    project: Any,
    file_path: str,
    language_registry: Any,
) -> dict[str, Any]:
    """Analyze code complexity.

    Line and structure counts come from the language pack. cyclomatic_complexity
    is one plus the file decision-node count. max_function_complexity and
    avg_function_complexity are routine scores. cognitive_complexity is the
    nesting-weighted decision sum. A language with no listed decision nodes
    does not walk and still returns cyclomatic_complexity 1.
    """
    abs_path = project.get_file_path(file_path)

    try:
        validate_file_access(abs_path, project.root_path)
    except SecurityError as e:
        raise SecurityError(f"Access denied: {e}") from e

    language = language_registry.language_for_file(file_path)
    if not language:
        raise ValueError(f"Could not detect language for {file_path}")

    identity = _complexity_identity(language, language_registry)
    cached = _disk_cache().get(abs_path, "complexity", language, identity)
    if cached is not None:
        return cast("dict[str, Any]", cached)

    try:
        source_bytes = read_binary_file(abs_path)
        processed = process(
            source_bytes.decode("utf-8"),
            ProcessConfig(
                language=language_registry.grammar_id(language),
                structure=True,
                imports=False,
                exports=False,
                comments=False,
                symbols=False,
                diagnostics=False,
                docstrings=False,
            ),
        )
        metrics = processed.metrics
        if metrics is None:
            raise ValueError(f"Language pack returned no metrics for {file_path}")

        function_count, class_count = _count_pack_structure(list(processed.structure))
        line_count = metrics.total_lines
        comment_lines = metrics.comment_lines
        empty_lines = metrics.blank_lines
        code_lines = metrics.code_lines
        comment_ratio = comment_lines / line_count if line_count > 0 else 0
        avg_func_lines = float(code_lines / function_count if function_count > 0 else code_lines)
        cyclomatic_complexity = 1
        max_function_complexity = 0
        avg_function_complexity = 0.0
        cognitive_complexity = 0
        decision_types = _COMPLEXITY_NODES.get(language)
        if decision_types:
            tree = _tree_for_bytes(abs_path, language, source_bytes)
            if tree is None:
                parser = create_parser(language_registry.get_language(language))
                tree = parse_source(source_bytes, parser)
            scores: list[int] = []
            decisions, cognitive_complexity = _walk_complexity(
                tree.root_node,
                frozenset(decision_types),
                frozenset(_ROUTINE_NODES.get(language, [])),
                0,
                [],
                scores,
            )
            cyclomatic_complexity += decisions
            if scores:
                max_function_complexity = max(scores)
                avg_function_complexity = round(sum(scores) / len(scores), 2)
        result = {
            "line_count": line_count,
            "code_lines": code_lines,
            "empty_lines": empty_lines,
            "comment_lines": comment_lines,
            "comment_ratio": comment_ratio,
            "function_count": function_count,
            "class_count": class_count,
            "avg_function_lines": round(avg_func_lines, 2),
            "cyclomatic_complexity": cyclomatic_complexity,
            "max_function_complexity": max_function_complexity,
            "avg_function_complexity": avg_function_complexity,
            "cognitive_complexity": cognitive_complexity,
            "language": language,
        }
        _disk_cache().put(source_bytes, "complexity", language, identity, result)
        return result

    except Exception as e:
        raise ValueError(f"Error analyzing complexity in {file_path}: {e}") from e
