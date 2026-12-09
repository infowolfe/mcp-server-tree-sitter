"""Stdio client over the committed language samples.

The files in tests/fixtures/languages are the targets. A tool that is never called
fails the test. A language tool fails it when the server's result does not contain
that file's symbol, capture, or root node. APL is a target too, but the pack has
no grammar, so the client must see an error rather than a tree.
"""

import json
import os
import shutil
import sys
import tempfile
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path
from typing import NoReturn, TextIO

import pytest
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

SRC = Path(__file__).resolve().parent.parent / "src"
SMOKE_CONFIG = Path(__file__).resolve().parent / "fixtures" / "smoke_config.yaml"
LANGUAGE_FIXTURES = Path(__file__).resolve().parent / "fixtures" / "languages"


def _fixture(name: str) -> str:
    """Return one committed language target. The client session parses this file."""
    return (LANGUAGE_FIXTURES / name).read_text(encoding="utf-8")


SERVER_ARGS = ["-m", "mcp_server_tree_sitter.server"]
READ_TIMEOUT = timedelta(seconds=120)


@dataclass(frozen=True)
class _Spec:
    """One language file and the client-visible result that file must produce."""

    language: str
    path: str
    source: str
    token: str
    root: str
    symbol_kind: str | None = None
    symbol_name: str | None = None
    scope_name: str | None = None
    template: str | None = None
    capture: str | None = None
    query: str | None = None
    complexity: tuple[int, int] | None = None
    dependency: tuple[str, str] | None = None
    detected: bool = True


def _specs() -> tuple[_Spec, ...]:
    """Files the extension map can name, plus XML via the get_ast language argument."""
    return (
        _Spec(
            "python",
            "app.py",
            _fixture("app.py"),
            "greet",
            "module",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
            dependency=("module", "os"),
        ),
        _Spec(
            "javascript",
            "app.js",
            _fixture("app.js"),
            "greet",
            "program",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
            dependency=("source", "'os'"),
        ),
        _Spec(
            "javascript",
            "app.jsx",
            _fixture("app.jsx"),
            "greet",
            "program",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
        ),
        _Spec(
            "typescript",
            "app.ts",
            _fixture("app.ts"),
            "greet",
            "program",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
        ),
        _Spec(
            "tsx",
            "app.tsx",
            _fixture("app.tsx"),
            "greet",
            "program",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
        ),
        _Spec(
            "rust",
            "app.rs",
            _fixture("app.rs"),
            "greet",
            "source_file",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
            dependency=("name", "io"),
        ),
        _Spec(
            "go",
            "app.go",
            _fixture("app.go"),
            "greet",
            "source_file",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
            dependency=("path", '"fmt"'),
        ),
        _Spec(
            "java",
            "App.java",
            _fixture("App.java"),
            "greet",
            "program",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(0, 1),
            dependency=("class", "List"),
        ),
        _Spec(
            "c",
            "app.c",
            _fixture("app.c"),
            "greet",
            "translation_unit",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
        ),
        _Spec(
            "cpp",
            "app.cpp",
            _fixture("app.cpp"),
            "greet",
            "translation_unit",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
        ),
        _Spec(
            "csharp",
            "App.cs",
            _fixture("App.cs"),
            "Greet",
            "compilation_unit",
            symbol_kind="methods",
            symbol_name="Greet",
            scope_name="Greet",
            template="methods",
            capture="method.name",
            complexity=(0, 1),
        ),
        _Spec(
            "swift",
            "App.swift",
            _fixture("App.swift"),
            "greet",
            "source_file",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
        ),
        _Spec(
            "dart",
            "app.dart",
            _fixture("app.dart"),
            "greet",
            "program",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(0, 0),
        ),
        _Spec(
            "kotlin",
            "App.kt",
            _fixture("App.kt"),
            "greet",
            "source_file",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
        ),
        _Spec(
            "julia",
            "app.jl",
            _fixture("app.jl"),
            "greet",
            "source_file",
            symbol_kind="functions",
            symbol_name="greet",
            scope_name="greet",
            template="functions",
            capture="function.name",
            complexity=(1, 0),
        ),
        _Spec(
            "clojure",
            "app.clj",
            _fixture("app.clj"),
            "greet",
            "source",
            symbol_kind="functions",
            symbol_name="greet",
            template="functions",
            capture="function.name",
            complexity=(0, 0),
        ),
        _Spec(
            "css",
            "app.css",
            _fixture("app.css"),
            "greet",
            "stylesheet",
            symbol_kind="classes",
            symbol_name="greet",
            template="classes",
            capture="class.name",
            complexity=(0, 0),
        ),
        _Spec(
            "css_modules",
            "styles.module.css",
            _fixture("styles.module.css"),
            "greet",
            "stylesheet",
            symbol_kind="classes",
            symbol_name="greet",
            template="classes",
            capture="class.name",
            complexity=(0, 0),
        ),
        _Spec(
            "scss",
            "app.scss",
            _fixture("app.scss"),
            "$greet",
            "stylesheet",
            symbol_kind="variables",
            symbol_name="$greet",
            template="variables",
            capture="variable.name",
        ),
        _Spec(
            "scss_modules",
            "styles.module.scss",
            _fixture("styles.module.scss"),
            "$greet",
            "stylesheet",
            symbol_kind="variables",
            symbol_name="$greet",
            template="variables",
            capture="variable.name",
        ),
        _Spec("ruby", "app.rb", _fixture("app.rb"), "greet", "program", query="(identifier) @name"),
        _Spec(
            "php",
            "app.php",
            _fixture("app.php"),
            "greet",
            "program",
            query="(name) @name",
        ),
        _Spec(
            "scala",
            "App.scala",
            _fixture("App.scala"),
            "greet",
            "compilation_unit",
            query="(identifier) @name",
        ),
        _Spec(
            "lua",
            "app.lua",
            _fixture("app.lua"),
            "greet",
            "chunk",
            query="(identifier) @name",
        ),
        _Spec("haskell", "App.hs", _fixture("App.hs"), "greet", "haskell", query="(variable) @name"),
        _Spec("ocaml", "app.ml", _fixture("app.ml"), "greet", "compilation_unit", query="(value_name) @name"),
        _Spec("bash", "app.sh", _fixture("app.sh"), "greet", "program", query="(word) @name"),
        _Spec("yaml", "app.yaml", _fixture("app.yaml"), "greet", "stream", query="(block_mapping_pair) @pair"),
        _Spec("json", "app.json", _fixture("app.json"), "greet", "document", query="(string) @s"),
        _Spec("markdown", "app.md", _fixture("app.md"), "greet", "document", query="(atx_heading) @h"),
        _Spec("html", "app.html", _fixture("app.html"), "greet", "document", query="(text) @t"),
        _Spec("sql", "app.sql", _fixture("app.sql"), "greet", "program", query="(identifier) @name"),
        _Spec(
            "proto",
            "app.proto",
            _fixture("app.proto"),
            "Greet",
            "source_file",
            query="(message_name) @name",
        ),
        _Spec(
            "elm",
            "App.elm",
            _fixture("App.elm"),
            "greet",
            "file",
            query="(lower_case_identifier) @name",
        ),
        _Spec(
            "elixir",
            "app.ex",
            _fixture("app.ex"),
            "greet",
            "source",
            query="(identifier) @name",
        ),
        _Spec(
            "objc",
            "app.m",
            _fixture("app.m"),
            "greet",
            "translation_unit",
            query="(method_definition (identifier) @name)",
        ),
        _Spec(
            "xml",
            "app.xml",
            _fixture("app.xml"),
            "greet",
            "document",
            query="(Name) @name",
            detected=False,
        ),
    )


def _fail(message: str, detail: str) -> NoReturn:
    raise AssertionError(f"{message}\n--- server output ---\n{detail}")


def _content_text(result: object) -> str:
    parts: list[str] = []
    for block in getattr(result, "content", None) or []:
        text = getattr(block, "text", None)
        parts.append(repr(block) if text is None else text)
    return "\n".join(parts)


def _stdio_detail(errlog: TextIO) -> str:
    errlog.flush()
    try:
        return Path(errlog.name).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return f"<stderr unavailable: {exc}>"


def _require_ok(result: object, label: str, detail: str) -> None:
    if getattr(result, "isError", None) is True:
        _fail(f"{label} returned an error: {_content_text(result)}", detail)


def _require_error(result: object, label: str, detail: str) -> str:
    text = _content_text(result)
    if getattr(result, "isError", None) is not True:
        _fail(f"{label} was a success payload, not an error: {text}", detail)
    return text


def _json_object(result: object, label: str, detail: str) -> dict[str, object]:
    _require_ok(result, label, detail)
    content = getattr(result, "content", None) or []
    if not content:
        _fail(f"{label} returned no content", detail)
    try:
        parsed = json.loads(content[0].text)
    except (json.JSONDecodeError, AttributeError) as exc:
        _fail(f"{label} did not return JSON: {_content_text(result)} ({exc})", detail)
    if not isinstance(parsed, dict):
        _fail(f"{label} returned {type(parsed).__name__}, not an object: {parsed!r}", detail)
    return parsed


def _payloads(result: object, label: str, detail: str) -> list[object]:
    _require_ok(result, label, detail)
    values: list[object] = []
    for block in getattr(result, "content", None) or []:
        text = getattr(block, "text", "")
        try:
            parsed = json.loads(text)
        except json.JSONDecodeError:
            values.append(text)
            continue
        if isinstance(parsed, list):
            values.extend(parsed)
        else:
            values.append(parsed)
    return values


def _names(symbols: dict[str, object], kind: str) -> list[str]:
    rows = symbols.get(kind, [])
    if not isinstance(rows, list):
        return []
    return [row["name"] for row in rows if isinstance(row, dict) and isinstance(row.get("name"), str)]


def _cursor(source: str, token: str) -> tuple[int, int]:
    row = next(index for index, line in enumerate(source.splitlines()) if token in line)
    return row, source.splitlines()[row].index(token)


def _node_types(node: object) -> set[str]:
    found: set[str] = set()
    if not isinstance(node, dict):
        return found
    kind = node.get("type")
    if isinstance(kind, str):
        found.add(kind)
    children = node.get("children")
    if isinstance(children, list):
        for child in children:
            found.update(_node_types(child))
    return found


def _protocol_env() -> dict[str, str]:
    env = {
        key: value
        for key, value in os.environ.items()
        if key != "MCP_TS_CONFIG_PATH" and not key.startswith("MCP_TS_SERVICE")
    }
    env["PYTHONPATH"] = str(SRC)
    env["PYTHONUNBUFFERED"] = "1"
    env["MCP_TS_CONFIG_PATH"] = str(SMOKE_CONFIG)
    env["MCP_TS_CACHE_DIR"] = tempfile.mkdtemp(prefix="mcp-ts-lang-cache-")
    return env


def _write_project(parent: Path) -> Path:
    """Create ``proj`` from the committed language targets, plus sibling ``projbar``."""
    project = parent / "proj"
    sibling = parent / "projbar"
    project.mkdir()
    sibling.mkdir()
    (project / ".git").mkdir()
    shutil.copytree(LANGUAGE_FIXTURES, project, dirs_exist_ok=True)
    planted = {path.name for path in LANGUAGE_FIXTURES.iterdir() if path.is_file()}
    covered = {spec.path for spec in _specs()} | {"app.apl"}
    if planted != covered:
        raise AssertionError(f"language targets and client specs diverged: {sorted(planted ^ covered)}")
    (project / "secret.txt").write_text("secret-in-project\n", encoding="utf-8")
    (project / "bad.bin").write_bytes(b"\xff\xfe")
    (sibling / "s.txt").write_text("secret-sibling\n", encoding="utf-8")
    return project.resolve()


def _expected_languages() -> dict[str, int]:
    counts: dict[str, int] = {}
    for spec in _specs():
        if spec.detected:
            counts[spec.language] = counts.get(spec.language, 0) + 1
    return counts


def _rewrite_keeping_mtime(path: Path, source: str) -> None:
    before = path.stat()
    path.write_text(source, encoding="utf-8")
    os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))


async def _call(
    session: ClientSession,
    called: set[str],
    name: str,
    arguments: dict[str, object],
) -> object:
    called.add(name)
    return await session.call_tool(name, arguments)


def _capture_name(query: str) -> str:
    """Return the capture after the last @, stopping before a closing parenthesis."""
    tail = query.rsplit("@", 1)[-1].strip()
    prefix: list[str] = []
    for char in tail:
        if char.isalnum() or char in "._":
            prefix.append(char)
            continue
        break
    if not prefix:
        raise AssertionError(f"query has no capture name: {query}")
    return "".join(prefix)


def _capture_texts(items: list[object], capture: str) -> list[str]:
    return [
        item["text"]
        for item in items
        if isinstance(item, dict) and item.get("capture") == capture and isinstance(item.get("text"), str)
    ]


async def _assert_capture(
    session: ClientSession,
    called: set[str],
    errlog: TextIO,
    spec: _Spec,
    query: str,
    capture: str,
    label: str,
) -> None:
    arguments: dict[str, object] = {
        "project": "languages",
        "query": query,
        "file_path": spec.path,
        "capture_filter": capture,
    }
    if not spec.detected:
        arguments["language"] = spec.language
    result = await _call(session, called, "run_query", arguments)
    texts = _capture_texts(_payloads(result, label, _stdio_detail(errlog)), capture)
    if spec.token not in texts and not any(spec.token in text for text in texts):
        _fail(f"{label} did not capture {spec.token!r} in {spec.path}: {texts!r}", _stdio_detail(errlog))


async def _assert_parsed(
    session: ClientSession,
    called: set[str],
    errlog: TextIO,
    spec: _Spec,
) -> dict[str, object]:
    detail = _stdio_detail(errlog)
    file_args: dict[str, object] = {"project": "languages", "path": spec.path}
    result = await _call(session, called, "get_file", file_args)
    if spec.source not in _content_text(result):
        _fail(f"get_file {spec.path} was not the source", detail)
    result = await _call(session, called, "get_file_metadata", file_args)
    metadata = _json_object(result, f"get_file_metadata {spec.path}", detail)
    if metadata.get("size") != len(spec.source.encode()) or metadata.get("line_count") != spec.source.count("\n"):
        _fail(f"get_file_metadata {spec.path} did not match the file: {metadata!r}", detail)
    ast_args: dict[str, object] = {"project": "languages", "path": spec.path, "include_text": True}
    if not spec.detected:
        ast_args["language"] = spec.language
    result = await _call(session, called, "get_ast", ast_args)
    parsed = _json_object(result, f"get_ast {spec.path}", detail)
    tree = parsed.get("tree")
    if parsed.get("language") != spec.language or not isinstance(tree, dict) or tree.get("type") != spec.root:
        _fail(f"get_ast {spec.path} was {parsed.get('language')!r} {tree!r}", detail)
    if spec.token not in json.dumps(tree):
        _fail(f"get_ast {spec.path} tree did not contain {spec.token!r}", detail)
    if spec.detected:
        row, column = _cursor(spec.source, spec.token)
        # A zero-width point on the first column can resolve to the file root.
        # One column in is still on the token, and that node is the token.
        line = spec.source.splitlines()[row]
        point = column + 1 if column + 1 < len(line) else column
        result = await _call(
            session,
            called,
            "get_node_at_position",
            {"project": "languages", "path": spec.path, "row": row, "column": point},
        )
        node = _json_object(result, f"get_node_at_position {spec.path}", detail)
        start = node.get("start_point")
        end = node.get("end_point")
        node_type = node.get("type")
        covers = (
            node.get("text") == spec.token
            and isinstance(node_type, str)
            and node_type not in ("", spec.root)
            and isinstance(start, dict)
            and start.get("row") == row
            and isinstance(start.get("column"), int)
            and start["column"] <= point
            and isinstance(end, dict)
            and (end.get("row"), end.get("column")) > (row, point)
        )
        if not covers:
            _fail(f"node at {spec.token!r} in {spec.path} was {node!r}", detail)
        result = await _call(
            session,
            called,
            "get_enclosing_scope",
            {"project": "languages", "path": spec.path, "row": row, "column": column},
        )
        scope = _json_object(result, f"get_enclosing_scope {spec.path}", detail)
        if spec.scope_name is not None and (scope.get("name") != spec.scope_name or scope.get("kind") != "function"):
            _fail(f"scope of {spec.path} was {scope.get('kind')!r} {scope.get('name')!r}", detail)
        elif spec.scope_name is None and spec.token not in json.dumps(scope):
            _fail(f"scope of {spec.path} did not contain {spec.token!r}: {scope!r}", detail)
    return parsed


async def _assert_symbols_and_query(
    session: ClientSession,
    called: set[str],
    errlog: TextIO,
    spec: _Spec,
) -> None:
    detail = _stdio_detail(errlog)
    if spec.symbol_kind is not None and spec.symbol_name is not None:
        result = await _call(
            session,
            called,
            "get_symbols",
            {"project": "languages", "file_path": spec.path},
        )
        symbols = _json_object(result, f"get_symbols {spec.path}", detail)
        if spec.symbol_name not in _names(symbols, spec.symbol_kind):
            _fail(f"get_symbols {spec.path} missed {spec.symbol_name!r}: {symbols!r}", detail)
        if spec.language == "java" and "App" not in _names(symbols, "classes"):
            _fail(f"get_symbols App.java missed class App: {symbols!r}", detail)
        if spec.language == "csharp" and "App" not in _names(symbols, "classes"):
            _fail(f"get_symbols App.cs missed class App: {symbols!r}", detail)
    if spec.template is not None and spec.capture is not None:
        result = await _call(
            session,
            called,
            "get_query_template_tool",
            {"language": spec.language, "template_name": spec.template},
        )
        template = _json_object(result, f"template {spec.language}.{spec.template}", detail)
        query = template.get("query")
        if not isinstance(query, str) or spec.capture not in query:
            _fail(f"template {spec.language}.{spec.template} was {template!r}", detail)
        await _assert_capture(session, called, errlog, spec, query, spec.capture, f"template query {spec.path}")
        result = await _call(
            session,
            called,
            "build_query",
            {"language": spec.language, "patterns": [spec.template], "combine": "or"},
        )
        built = _json_object(result, f"build_query {spec.language}", detail)
        built_query = built.get("query")
        if not isinstance(built_query, str):
            _fail(f"build_query {spec.language} was {built!r}", detail)
        await _assert_capture(session, called, errlog, spec, built_query, spec.capture, f"built query {spec.path}")
    elif spec.query is not None:
        capture = _capture_name(spec.query)
        await _assert_capture(session, called, errlog, spec, spec.query, capture, f"query {spec.path}")
    if spec.complexity is not None:
        result = await _call(
            session,
            called,
            "analyze_complexity",
            {"project": "languages", "file_path": spec.path},
        )
        complexity = _json_object(result, f"analyze_complexity {spec.path}", detail)
        counts = (complexity.get("function_count"), complexity.get("class_count"))
        if counts != spec.complexity or complexity.get("language") != spec.language:
            _fail(f"complexity {spec.path} was {complexity!r}", detail)
    if spec.dependency is not None:
        result = await _call(
            session,
            called,
            "get_dependencies",
            {"project": "languages", "file_path": spec.path},
        )
        dependencies = _json_object(result, f"get_dependencies {spec.path}", detail)
        key, expected = spec.dependency
        values = dependencies.get(key)
        if not isinstance(values, list) or expected not in values:
            _fail(f"dependencies {spec.path} missed {expected!r}: {dependencies!r}", detail)


async def _assert_project_tools(
    session: ClientSession,
    called: set[str],
    errlog: TextIO,
    project: Path,
) -> None:
    detail = _stdio_detail(errlog)
    result = await _call(session, called, "list_projects_tool", {})
    projects = _payloads(result, "list_projects_tool", detail)
    listed = next((item for item in projects if isinstance(item, dict) and item.get("name") == "languages"), None)
    if not isinstance(listed, dict) or listed.get("languages") != _expected_languages():
        _fail(f"registered languages were {listed!r}", detail)
    result = await _call(session, called, "list_files", {"project": "languages", "pattern": "**/*.go"})
    go_files = _payloads(result, "list_files go", detail)
    if go_files != ["app.go"]:
        _fail(f"list_files **/*.go was {go_files!r}", detail)
    result = await _call(session, called, "list_files", {"project": "languages", "extensions": ["rs"]})
    rust_files = _payloads(result, "list_files rs", detail)
    if rust_files != ["app.rs"]:
        _fail(f"list_files extensions rs was {rust_files!r}", detail)
    result = await _call(
        session,
        called,
        "find_text",
        {"project": "languages", "pattern": "greet", "file_pattern": "**/*.go"},
    )
    hits = _payloads(result, "find_text go", detail)
    files = {item.get("file") for item in hits if isinstance(item, dict)}
    if files != {"app.go"}:
        _fail(f"find_text **/*.go searched outside go: {hits!r}", detail)
    result = await _call(
        session,
        called,
        "find_text",
        {"project": "languages", "pattern": "secret", "file_pattern": "**/*"},
    )
    blob = json.dumps(_payloads(result, "find_text sibling", detail))
    leaked = "secret-in-project" not in blob or "secret-sibling" in blob or "projbar" in blob or "foobar" in blob
    if leaked:
        _fail(f"find_text leaked a sibling or missed the project secret: {blob}", detail)
    result = await _call(
        session,
        called,
        "find_text",
        {"project": "languages", "pattern": "secret", "file_pattern": "../*/*"},
    )
    escaped = _payloads(result, "find_text parent", detail)
    if escaped:
        _fail(f"find_text ../*/* returned a payload: {escaped!r}", detail)
    result = await _call(session, called, "get_file", {"project": "languages", "path": "bad.bin"})
    bad_bin = _require_error(result, "get_file bad.bin", detail)
    undecodable = (
        "\ufffd" in bad_bin or "utf-8" not in bad_bin or "decode" not in bad_bin or "File not found" in bad_bin
    )
    if undecodable:
        _fail(f"get_file bad.bin was not a decode error: {bad_bin}", detail)
    result = await _call(
        session,
        called,
        "find_similar_code",
        {
            "project": "languages",
            "snippet": "def greet(name):\n    return name\n",
            "language": "python",
            "threshold": 0.6,
        },
    )
    similar = _payloads(result, "find_similar_code python", detail)
    python_hits = [item for item in similar if isinstance(item, dict) and item.get("file") == "app.py"]
    other = [item.get("file") for item in similar if isinstance(item, dict) and item.get("file") != "app.py"]
    if not python_hits or other:
        _fail(f"find_similar_code did not stay on app.py: {similar!r}", detail)
    result = await _call(
        session,
        called,
        "find_usage",
        {"project": "languages", "symbol": "greet", "file_path": "app.go"},
    )
    usages = _payloads(result, "find_usage go", detail)
    greet_in_go = [
        item
        for item in usages
        if isinstance(item, dict) and item.get("text") == "greet" and item.get("file") == "app.go"
    ]
    if not greet_in_go:
        _fail(f"find_usage missed greet in app.go: {usages!r}", detail)
    result = await _call(session, called, "find_usage", {"project": "languages", "symbol": "greet"})
    usage_error = _require_error(result, "find_usage without a language", detail)
    if "Either language or file_path must be provided" not in usage_error:
        _fail(f"find_usage failed for another reason: {usage_error}", detail)
    result = await _call(
        session,
        called,
        "analyze_project",
        {"project": "languages", "scan_depth": 1},
    )
    analysis = _json_object(result, "analyze_project", detail)
    languages = analysis.get("languages")
    key_files = analysis.get("key_files_analysis")
    if languages != _expected_languages() or not isinstance(key_files, dict):
        _fail(f"analyze_project languages were {languages!r}", detail)
    python_files = key_files.get("python")
    if not isinstance(python_files, list) or not python_files:
        _fail(f"analyze_project dropped python: {key_files!r}", detail)
    symbols = python_files[0].get("symbols") if isinstance(python_files[0], dict) else None
    if not isinstance(symbols, dict) or symbols.get("functions") != 1:
        _fail(f"analyze_project python symbols were {python_files!r}", detail)
    _ = project


async def _assert_query_tools(session: ClientSession, called: set[str], errlog: TextIO) -> None:
    detail = _stdio_detail(errlog)
    result = await _call(session, called, "list_query_templates_tool", {"language": "go"})
    listed = _json_object(result, "list_query_templates_tool go", detail)
    go_templates = listed.get("go")
    if not isinstance(go_templates, dict) or "functions" not in go_templates:
        _fail(f"go templates were {listed!r}", detail)
    result = await _call(session, called, "list_query_templates_tool", {"language": "ruby"})
    ruby = _json_object(result, "list_query_templates_tool ruby", detail)
    if ruby.get("ruby") != {}:
        _fail(f"ruby templates were {ruby!r}", detail)
    result = await _call(
        session,
        called,
        "get_query_template_tool",
        {"language": "python", "template_name": "functions"},
    )
    python_template = _json_object(result, "python functions template", detail)
    query = python_template.get("query")
    if not isinstance(query, str):
        _fail(f"python functions template was {python_template!r}", detail)
    result = await _call(
        session,
        called,
        "adapt_query",
        {"query": query, "from_language": "python", "to_language": "javascript"},
    )
    adapted = _json_object(result, "adapt_query", detail)
    adapted_query = adapted.get("adapted_query")
    if not isinstance(adapted_query, str) or "function_declaration" not in adapted_query:
        _fail(f"adapt_query did not translate the python function node: {adapted!r}", detail)
    result = await _call(
        session,
        called,
        "run_query",
        {
            "project": "languages",
            "query": adapted_query,
            "file_path": "app.js",
            "language": "javascript",
            "capture_filter": "function.name",
        },
    )
    texts = _capture_texts(_payloads(result, "adapted query", detail), "function.name")
    if "greet" not in texts:
        _fail(f"adapted javascript query missed greet: {texts!r}", detail)
    result = await _call(session, called, "get_node_types", {"language": "python"})
    python_types = _json_object(result, "get_node_types python", detail)
    result = await _call(session, called, "get_node_types", {"language": "go"})
    go_types = _json_object(result, "get_node_types go", detail)
    if "function_definition" not in python_types or "function_definition" in go_types:
        _fail(f"node types ignored the language: python={python_types!r} go={go_types!r}", detail)
    result = await _call(session, called, "get_ast", {"project": "languages", "path": "app.py"})
    tree = _json_object(result, "get_ast app.py types", detail).get("tree")
    if "function_definition" not in _node_types(tree):
        _fail(f"python AST did not contain the described function node: {tree!r}", detail)
    for language in {spec.language for spec in _specs()}:
        result = await _call(session, called, "check_language_available", {"language": language})
        status = _json_object(result, f"check_language_available {language}", detail)
        if status.get("status") != "success":
            _fail(f"{language} was not available: {status!r}", detail)
    result = await _call(session, called, "check_language_available", {"language": "not-a-language"})
    missing = _json_object(result, "check_language_available missing", detail)
    if missing.get("status") != "error":
        _fail(f"unknown language was available: {missing!r}", detail)
    result = await _call(session, called, "check_language_available", {"language": "objective_c"})
    objective_c = _json_object(result, "check_language_available objective_c", detail)
    if objective_c.get("status") != "success":
        _fail(f"listed objective_c id did not load the objc grammar: {objective_c!r}", detail)
    result = await _call(session, called, "check_language_available", {"language": "apl"})
    apl = _json_object(result, "check_language_available apl", detail)
    if apl.get("status") != "error":
        _fail(f"apl loaded despite not being in the pack: {apl!r}", detail)
    result = await _call(
        session,
        called,
        "get_ast",
        {"project": "languages", "path": "app.apl", "language": "apl"},
    )
    apl_parse = _require_error(result, "get_ast apl", detail)
    if "apl" not in apl_parse.lower() or "not available" not in apl_parse.lower():
        _fail(f"apl file parsed, or failed for another reason: {apl_parse}", detail)


async def _assert_cache_and_config(
    session: ClientSession,
    called: set[str],
    errlog: TextIO,
    project: Path,
) -> None:
    detail = _stdio_detail(errlog)
    target = project / "app.py"
    alpha = "def alpha():\n    return 1\n"
    beta = "def beta():\n    return 1\n"
    # Same-mtime staleness is out of scope. clear_cache must still expose alpha.
    _rewrite_keeping_mtime(target, alpha)
    result = await _call(session, called, "clear_cache", {"project": "languages", "file_path": "app.py"})
    cleared = _json_object(result, "clear_cache", detail)
    if cleared.get("status") != "success" or "app.py" not in str(cleared.get("message")):
        _fail(f"clear_cache was {cleared!r}", detail)
    result = await _call(session, called, "get_symbols", {"project": "languages", "file_path": "app.py"})
    refreshed = _names(_json_object(result, "get_symbols after clear", detail), "functions")
    if "alpha" not in refreshed or "greet" in refreshed:
        _fail(f"clear_cache did not expose alpha: {refreshed!r}", detail)
    _rewrite_keeping_mtime(target, beta)
    result = await _call(session, called, "configure", {"cache_enabled": False})
    configured = _json_object(result, "configure cache off", detail)
    cache = configured.get("cache")
    if not isinstance(cache, dict) or cache.get("enabled") is not False:
        _fail(f"configure did not disable the cache: {configured!r}", detail)
    result = await _call(session, called, "get_symbols", {"project": "languages", "file_path": "app.py"})
    names = _names(_json_object(result, "get_symbols cache off", detail), "functions")
    if "beta" not in names or "alpha" in names:
        _fail(f"disabling the cache still served alpha: {names!r}", detail)
    missing = project.parent / "missing.yaml"
    result = await _call(session, called, "diagnose_config", {"config_path": str(missing)})
    diagnosis = _json_object(result, "diagnose missing", detail)
    if diagnosis.get("exists") is not False or not diagnosis.get("error"):
        _fail(f"diagnose missing file was {diagnosis!r}", detail)
    broken = project.parent / "broken.yaml"
    broken.write_text("cache: [\n", encoding="utf-8")
    result = await _call(session, called, "diagnose_config", {"config_path": str(broken)})
    diagnosis = _json_object(result, "diagnose broken", detail)
    if diagnosis.get("yaml_valid") is not False or not diagnosis.get("error"):
        _fail(f"diagnose broken yaml was {diagnosis!r}", detail)
    valid = project.parent / "ttl.yaml"
    valid.write_text("cache:\n  ttl_seconds: 11\n", encoding="utf-8")
    result = await _call(session, called, "diagnose_config", {"config_path": str(valid)})
    diagnosis = _json_object(result, "diagnose ttl", detail)
    after = diagnosis.get("config_after")
    if diagnosis.get("yaml_valid") is not True or not isinstance(after, dict) or after.get("cache.ttl_seconds") != 11:
        _fail(f"diagnose did not apply ttl 11: {diagnosis!r}", detail)


async def _assert_listed_languages(session: ClientSession, called: set[str], detail: str) -> None:
    """Every published language loads. The server package is not one of them."""
    result = await _call(session, called, "list_languages", {})
    available = _json_object(result, "list_languages", detail).get("available")
    if not isinstance(available, list) or not all(isinstance(language, str) for language in available):
        _fail(f"list_languages did not return language ids: {available!r}", detail)
    if not set(_expected_languages()).issubset(available):
        _fail(f"list_languages missed a mapped language: {available!r}", detail)
    if "mcp_ng" in available:
        _fail(f"list_languages published the server package as a language: {available!r}", detail)
    for language in available:
        result = await _call(session, called, "check_language_available", {"language": language})
        status = _json_object(result, f"check_language_available listed {language}", detail)
        if status.get("status") != "success":
            _fail(f"listed language {language} did not load: {status!r}", detail)
    result = await _call(session, called, "check_language_available", {"language": "mcp_ng"})
    mcp_ng = _json_object(result, "check_language_available mcp_ng", detail)
    if mcp_ng.get("status") != "error":
        _fail(f"mcp_ng loaded as a grammar: {mcp_ng!r}", detail)


async def _exercise(session: ClientSession, project: Path, errlog: TextIO) -> None:
    called: set[str] = set()
    detail = _stdio_detail(errlog)
    listed = await session.list_tools()
    tool_names = {tool.name for tool in listed.tools}
    result = await _call(session, called, "register_project_tool", {"path": str(project), "name": "languages"})
    registered = _json_object(result, "register_project_tool", detail)
    if registered.get("root_path") != str(project):
        _fail(f"register root was {registered.get('root_path')!r}, not {project}", detail)
    if registered.get("languages") != _expected_languages():
        _fail(f"register languages were {registered.get('languages')!r}", detail)
    await _assert_listed_languages(session, called, detail)
    for spec in _specs():
        await _assert_parsed(session, called, errlog, spec)
        await _assert_symbols_and_query(session, called, errlog, spec)
    result = await _call(session, called, "get_symbols", {"project": "languages", "file_path": "app.rb"})
    ruby_error = _require_error(result, "get_symbols ruby", detail)
    if "No query templates" not in ruby_error:
        _fail(f"ruby symbols failed for another reason: {ruby_error}", detail)
    result = await _call(session, called, "analyze_complexity", {"project": "languages", "file_path": "app.rb"})
    ruby_complexity = _json_object(result, "analyze_complexity ruby", detail)
    ruby_lines = len((project / "app.rb").read_text(encoding="utf-8").splitlines())
    if (
        ruby_complexity.get("language") != "ruby"
        or ruby_complexity.get("line_count") != ruby_lines
        or ruby_complexity.get("cyclomatic_complexity") != 1
    ):
        _fail(f"ruby complexity was {ruby_complexity!r}", detail)
    result = await _call(session, called, "get_dependencies", {"project": "languages", "file_path": "App.cs"})
    csharp_dependencies = _require_error(result, "get_dependencies csharp", detail)
    if (
        "Import query not available for csharp" not in csharp_dependencies
        or "Could not detect language" in csharp_dependencies
    ):
        _fail(f"csharp dependencies failed for another reason: {csharp_dependencies}", detail)
    result = await _call(session, called, "get_ast", {"project": "languages", "path": "app.xml"})
    xml_error = _require_error(result, "get_ast xml without a language", detail)
    if "Could not detect language for app.xml" not in xml_error:
        _fail(f"xml parse failed for another reason: {xml_error}", detail)
    await _assert_project_tools(session, called, errlog, project)
    await _assert_query_tools(session, called, errlog)
    await _assert_cache_and_config(session, called, errlog, project)
    result = await _call(session, called, "remove_project_tool", {"name": "languages"})
    _require_ok(result, "remove_project_tool", detail)
    result = await _call(session, called, "get_symbols", {"project": "languages", "file_path": "app.py"})
    removed = _require_error(result, "get_symbols after remove", detail)
    if "Project 'languages' not found" not in removed:
        _fail(f"get_symbols after remove failed for another reason: {removed}", detail)
    result = await _call(session, called, "list_projects_tool", {})
    remaining = _payloads(result, "list_projects after remove", detail)
    if any(isinstance(item, dict) and item.get("name") == "languages" for item in remaining):
        _fail(f"remove_project_tool left the project registered: {remaining!r}", detail)
    missing = tool_names - called
    if missing:
        _fail(f"client never called {sorted(missing)}", _stdio_detail(errlog))


@pytest.mark.asyncio(loop_scope="function")
async def test_language_client() -> None:
    """One stdio session over the committed language samples."""
    env = _protocol_env()
    try:
        with tempfile.TemporaryDirectory(prefix="mcp-ts-languages-") as tmp:
            project = _write_project(Path(tmp))
            stderr_path = Path(env["MCP_TS_CACHE_DIR"]) / "stderr.txt"
            with stderr_path.open("w", encoding="utf-8") as errlog:
                params = StdioServerParameters(
                    command=sys.executable,
                    args=[*SERVER_ARGS, "--config", str(SMOKE_CONFIG)],
                    env=env,
                )
                async with (
                    stdio_client(params, errlog=errlog) as (read, write),
                    ClientSession(read, write, read_timeout_seconds=READ_TIMEOUT) as session,
                ):
                    await session.initialize()
                    await _exercise(session, project, errlog)
    finally:
        shutil.rmtree(env["MCP_TS_CACHE_DIR"], ignore_errors=True)
