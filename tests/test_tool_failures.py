"""Failure contracts for one stdio client.

A tool error is not proof of the failure under test. Each test requires the
specific signal, and a valid call that must not produce it. A decode error, a
missing file, a missing project, a bad query, and a parse error are different
failures. ``find_text`` must not match by stripping the pattern.
"""

import asyncio
import json
import os
import shutil
import sys
import tempfile
import threading
from concurrent.futures import Future
from datetime import timedelta
from pathlib import Path
from typing import Any, NoReturn, TextIO

import pytest
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

SRC = Path(__file__).resolve().parent.parent / "src"
SMOKE_CONFIG = Path(__file__).resolve().parent / "fixtures" / "smoke_config.yaml"
SERVER_ARGS = ["-m", "mcp_server_tree_sitter.server"]
READ_TIMEOUT = timedelta(seconds=120)
PROJECT = "anti"


def _protocol_env(cache: Path) -> dict[str, str]:
    env = {
        key: value
        for key, value in os.environ.items()
        if key != "MCP_TS_CONFIG_PATH" and not key.startswith("MCP_TS_SERVICE")
    }
    env["PYTHONPATH"] = str(SRC)
    env["PYTHONUNBUFFERED"] = "1"
    env["MCP_TS_CONFIG_PATH"] = str(SMOKE_CONFIG)
    env["MCP_TS_CACHE_DIR"] = str(cache)
    return env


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


class _AntiServer:
    """Stdio server for one prepared project. Tests share it and must not remove it."""

    def __init__(self, project: Path, cache: Path) -> None:
        self.project = project
        self._cache = cache
        self._loop = asyncio.new_event_loop()
        self._started = threading.Event()
        self._errlog: TextIO | None = None
        self._queue: asyncio.Queue[tuple[str, dict[str, Any], Future[object]] | None] | None = None
        self._error: BaseException | None = None
        self._thread = threading.Thread(target=self._run, name="mcp-anti-server", daemon=True)
        self._thread.start()
        if not self._started.wait(timeout=60):
            self.close()
            raise RuntimeError("tool failure server did not start")
        if self._error is not None:
            error = self._error
            self.close()
            raise error

    def _run(self) -> None:
        asyncio.set_event_loop(self._loop)
        try:
            self._loop.run_until_complete(self._serve())
        except BaseException as exc:
            self._error = exc
            self._started.set()

    async def _serve(self) -> None:
        env = _protocol_env(self._cache)
        stderr_path = self._cache / "stderr.txt"
        errlog = stderr_path.open("w", encoding="utf-8")
        self._errlog = errlog
        params = StdioServerParameters(
            command=sys.executable,
            args=[*SERVER_ARGS, "--config", str(SMOKE_CONFIG)],
            env=env,
        )
        queue: asyncio.Queue[tuple[str, dict[str, Any], Future[object]] | None] = asyncio.Queue()
        self._queue = queue
        try:
            async with (
                stdio_client(params, errlog=errlog) as (read, write),
                ClientSession(read, write, read_timeout_seconds=READ_TIMEOUT) as session,
            ):
                await session.initialize()
                registered = await session.call_tool(
                    "register_project_tool",
                    {"path": str(self.project.resolve()), "name": PROJECT},
                )
                if getattr(registered, "isError", None) is True:
                    raise RuntimeError(f"register_project_tool failed: {_content_text(registered)}")
                self._started.set()
                await self._dispatch(session, queue)
        finally:
            errlog.close()

    async def _dispatch(
        self,
        session: ClientSession,
        queue: asyncio.Queue[tuple[str, dict[str, Any], Future[object]] | None],
    ) -> None:
        while True:
            item = await queue.get()
            if item is None:
                return
            name, arguments, done = item
            try:
                done.set_result(await session.call_tool(name, arguments))
            except BaseException as exc:
                done.set_exception(exc)

    def call(self, name: str, arguments: dict[str, Any]) -> object:
        if self._queue is None or self._loop.is_closed():
            raise RuntimeError("tool failure server is not running")
        done: Future[object] = Future()
        self._loop.call_soon_threadsafe(self._queue.put_nowait, (name, arguments, done))
        return done.result(timeout=READ_TIMEOUT.total_seconds())

    def detail(self) -> str:
        if self._errlog is None:
            return ""
        return _stdio_detail(self._errlog)

    def close(self) -> None:
        if self._queue is not None and self._loop.is_running():
            self._loop.call_soon_threadsafe(self._queue.put_nowait, None)
        self._thread.join(timeout=30)


def _layout(root: Path) -> Path:
    """Build a project, a sibling secret, and an unregistered extra directory."""
    project = root / "proj"
    project.mkdir()
    (project / ".git").mkdir()
    (project / "app.py").write_text("def greet(name):\n    return name\n", encoding="utf-8")
    (project / "app.xml").write_text("<root><item>greet</item></root>\n", encoding="utf-8")
    (project / "foobar.py").write_text("foobar\n", encoding="utf-8")
    (project / "bad.bin").write_bytes(b"\xff\xfe")
    sibling = root / "projbar"
    sibling.mkdir()
    (sibling / "s.txt").write_text("secret-sibling\n", encoding="utf-8")
    extra = root / "extra"
    extra.mkdir()
    (extra / ".git").mkdir()
    (extra / "app.py").write_text("def extra():\n    return 1\n", encoding="utf-8")
    return project


def _fail(server: _AntiServer, message: str) -> NoReturn:
    raise AssertionError(f"{message}\n--- server output ---\n{server.detail()}")


def _text(result: object) -> str:
    return _content_text(result)


def _error(server: _AntiServer, name: str, arguments: dict[str, Any], label: str) -> str:
    result = server.call(name, arguments)
    text = _text(result)
    if getattr(result, "isError", None) is not True:
        _fail(server, f"{label} was a success payload, not an error: {text}")
    return text


def _ok(server: _AntiServer, name: str, arguments: dict[str, Any], label: str) -> object:
    result = server.call(name, arguments)
    if getattr(result, "isError", None) is True:
        _fail(server, f"{label} returned an error: {_text(result)}")
    return result


def _values(result: object) -> list[object]:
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


def _object(server: _AntiServer, name: str, arguments: dict[str, Any], label: str) -> dict[str, Any]:
    result = _ok(server, name, arguments, label)
    values = _values(result)
    if len(values) != 1 or not isinstance(values[0], dict):
        _fail(server, f"{label} was not one object: {values!r}")
    return values[0]


def _specific(server: _AntiServer, text: str, phrase: str, absent: tuple[str, ...], label: str) -> None:
    if phrase not in text or any(other in text for other in absent):
        _fail(server, f"{label} failed for another reason: {text}")


@pytest.fixture(scope="module")
def anti_server() -> object:
    """One server. Each test still names one failure contract."""
    root = Path(tempfile.mkdtemp(prefix="mcp-ts-anti-"))
    cache = Path(tempfile.mkdtemp(prefix="mcp-ts-anti-cache-"))
    project = _layout(root)
    server = _AntiServer(project, cache)
    try:
        yield server
    finally:
        server.close()
        shutil.rmtree(root, ignore_errors=True)
        shutil.rmtree(cache, ignore_errors=True)


def test_get_file_decode_error_is_not_a_missing_file(anti_server: _AntiServer) -> None:
    """bad.bin is undecodable. A missing file must not satisfy that check."""
    text = _error(anti_server, "get_file", {"project": PROJECT, "path": "bad.bin"}, "bad.bin")
    _specific(anti_server, text, "utf-8", ("File not found", "outside project root", "\ufffd"), "bad.bin")
    if "decode" not in text:
        _fail(anti_server, f"bad.bin was not a decode error: {text}")
    source = _text(_ok(anti_server, "get_file", {"project": PROJECT, "path": "app.py"}, "app.py"))
    if "def greet" not in source:
        _fail(anti_server, f"app.py was not readable: {source!r}")


def test_get_file_missing_is_not_a_decode_error(anti_server: _AntiServer) -> None:
    """missing.py is absent. A decode error must not satisfy that check."""
    text = _error(anti_server, "get_file", {"project": PROJECT, "path": "missing.py"}, "missing.py")
    _specific(anti_server, text, "File not found: missing.py", ("utf-8", "outside project root"), "missing.py")


def test_get_file_metadata_missing_is_not_found(anti_server: _AntiServer) -> None:
    """Metadata for a missing file is not found. A real file still has a size."""
    text = _error(
        anti_server,
        "get_file_metadata",
        {"project": PROJECT, "path": "missing.py"},
        "missing metadata",
    )
    _specific(anti_server, text, "File not found: missing.py", ("utf-8", "Project "), "missing metadata")
    info = _object(anti_server, "get_file_metadata", {"project": PROJECT, "path": "app.py"}, "app.py metadata")
    if info.get("path") != "app.py" or not isinstance(info.get("size"), int):
        _fail(anti_server, f"app.py metadata was {info!r}")


def test_path_outside_project_is_not_read(anti_server: _AntiServer) -> None:
    """A sibling path is rejected. It is not returned as file text."""
    arguments = {"project": PROJECT, "path": "../projbar/s.txt"}
    for name in ("get_file", "get_file_metadata", "get_ast", "get_symbols"):
        args = arguments if name != "get_symbols" else {"project": PROJECT, "file_path": "../projbar/s.txt"}
        text = _error(anti_server, name, args, name)
        _specific(anti_server, text, "outside project root", ("secret-sibling",), name)
    source = _text(_ok(anti_server, "get_file", {"project": PROJECT, "path": "app.py"}, "app.py"))
    if "secret-sibling" in source or "def greet" not in source:
        _fail(anti_server, f"in-project read was {source!r}")


def test_run_query_invalid_syntax_is_not_a_missing_language(anti_server: _AntiServer) -> None:
    """An unclosed query is a query error. A valid query still captures greet."""
    text = _error(
        anti_server,
        "run_query",
        {"project": PROJECT, "query": "(((", "language": "python"},
        "bad query",
    )
    _specific(anti_server, text, "Unexpected EOF", ("Language is required", "not found"), "bad query")
    result = _ok(
        anti_server,
        "run_query",
        {"project": PROJECT, "query": "(identifier) @name", "language": "python"},
        "identifier query",
    )
    if "greet" not in _text(result):
        _fail(anti_server, f"valid query missed greet: {_text(result)}")


def test_run_query_without_language_or_file(anti_server: _AntiServer) -> None:
    """A project query without a language is not an invalid-query error."""
    text = _error(
        anti_server,
        "run_query",
        {"project": PROJECT, "query": "(identifier) @name"},
        "query without language",
    )
    _specific(
        anti_server,
        text,
        "Language is required when file_path is not provided",
        ("Unexpected EOF",),
        "query without language",
    )


def test_find_text_invalid_regex_is_not_no_matches(anti_server: _AntiServer) -> None:
    """An invalid regex is an error. A literal greet search still hits app.py."""
    text = _error(
        anti_server,
        "find_text",
        {"project": PROJECT, "pattern": "(", "use_regex": True},
        "bad regex",
    )
    _specific(anti_server, text, "Invalid regular expression", ("must not be empty",), "bad regex")
    result = _ok(anti_server, "find_text", {"project": PROJECT, "pattern": "greet"}, "greet")
    files = {item.get("file") for item in _values(result) if isinstance(item, dict)}
    if "app.py" not in files or "foobar.py" in files:
        _fail(anti_server, f"greet search was {files!r}")


def test_find_text_does_not_match_by_stripping(anti_server: _AntiServer) -> None:
    """Stripping a pattern is a false positive. The pattern is matched as given."""
    padded = _values(_ok(anti_server, "find_text", {"project": PROJECT, "pattern": " foo "}, "padded"))
    if padded:
        _fail(anti_server, f"' foo ' matched after stripping: {padded!r}")
    spaces = _values(_ok(anti_server, "find_text", {"project": PROJECT, "pattern": "  "}, "spaces"))
    texts = [item.get("text") for item in spaces if isinstance(item, dict)]
    if not any(isinstance(text, str) and "return name" in text for text in texts):
        _fail(anti_server, f"two spaces missed the indented line: {spaces!r}")
    if any(not isinstance(text, str) or "  " not in text for text in texts):
        _fail(anti_server, f"two spaces matched a line without them: {spaces!r}")
    empty = _error(anti_server, "find_text", {"project": PROJECT, "pattern": ""}, "empty pattern")
    _specific(anti_server, empty, "Search pattern must not be empty", ("def greet", "foobar"), "empty pattern")


def test_find_usage_requires_language_or_file(anti_server: _AntiServer) -> None:
    """No language and no file is that error. A file path still finds greet."""
    text = _error(anti_server, "find_usage", {"project": PROJECT, "symbol": "greet"}, "find_usage")
    _specific(anti_server, text, "Either language or file_path must be provided", ("not found",), "find_usage")
    result = _ok(
        anti_server,
        "find_usage",
        {"project": PROJECT, "symbol": "greet", "file_path": "app.py"},
        "find_usage app.py",
    )
    if "greet" not in _text(result):
        _fail(anti_server, f"find_usage missed greet: {_text(result)}")


def test_find_similar_code_requires_language(anti_server: _AntiServer) -> None:
    """A snippet without a language is not a failed parse."""
    snippet = "def greet(name):\n    return name\n"
    text = _error(
        anti_server,
        "find_similar_code",
        {"project": PROJECT, "snippet": snippet},
        "similar without language",
    )
    _specific(
        anti_server,
        text,
        "Language is required for find_similar_code",
        ("Failed to parse snippet",),
        "similar without language",
    )
    result = _ok(
        anti_server,
        "find_similar_code",
        {"project": PROJECT, "snippet": snippet, "language": "python"},
        "similar python",
    )
    files = {item.get("file") for item in _values(result) if isinstance(item, dict)}
    if files != {"app.py"}:
        _fail(anti_server, f"similar python was {files!r}")


def test_unparsed_snippet_is_not_a_similar_match(anti_server: _AntiServer) -> None:
    """A snippet the grammar cannot parse must not be reported as similar code."""
    result = _ok(
        anti_server,
        "find_similar_code",
        {"project": PROJECT, "snippet": "def (\n", "language": "python"},
        "broken snippet",
    )
    hits = [item for item in _values(result) if isinstance(item, dict) and item.get("file")]
    if hits:
        _fail(anti_server, f"unparsed snippet was reported as similar code: {hits!r}")


def test_get_query_template_missing_name(anti_server: _AntiServer) -> None:
    """A missing template name is not an empty query. A real template still loads."""
    text = _error(
        anti_server,
        "get_query_template_tool",
        {"language": "python", "template_name": "no-such-template"},
        "missing template",
    )
    _specific(anti_server, text, "No template 'no-such-template' for language 'python'", (), "missing template")
    template = _object(
        anti_server,
        "get_query_template_tool",
        {"language": "python", "template_name": "functions"},
        "functions template",
    )
    if "function_definition" not in str(template.get("query")):
        _fail(anti_server, f"functions template was {template!r}")


def test_build_query_rejects_combine_other_than_or(anti_server: _AntiServer) -> None:
    """combine 'and' is rejected. combine 'or' still returns the template."""
    text = _error(
        anti_server,
        "build_query",
        {"language": "python", "patterns": ["functions"], "combine": "and"},
        "combine and",
    )
    _specific(anti_server, text, "combine must be 'or', got 'and'", (), "combine and")
    built = _object(
        anti_server,
        "build_query",
        {"language": "python", "patterns": ["functions"], "combine": "or"},
        "combine or",
    )
    if "function_definition" not in str(built.get("query")):
        _fail(anti_server, f"combine or was {built!r}")


def test_register_missing_path_does_not_register(anti_server: _AntiServer) -> None:
    """A missing directory is not registered. The prepared project stays registered."""
    missing = anti_server.project.parent / "no-such-dir"
    text = _error(
        anti_server,
        "register_project_tool",
        {"path": str(missing), "name": "ghost"},
        "missing project path",
    )
    _specific(anti_server, text, "Path does not exist", (), "missing project path")
    listed = _values(_ok(anti_server, "list_projects_tool", {}, "list projects"))
    names = {item.get("name") for item in listed if isinstance(item, dict)}
    if "ghost" in names or PROJECT not in names:
        _fail(anti_server, f"projects after a rejected register were {names!r}")


def test_remove_unknown_project_is_not_success(anti_server: _AntiServer) -> None:
    """Removing an unknown name fails. Removing a project that was registered succeeds."""
    extra = anti_server.project.parent / "extra"
    registered = _object(
        anti_server,
        "register_project_tool",
        {"path": str(extra), "name": "extra"},
        "register extra",
    )
    if registered.get("name") != "extra":
        _fail(anti_server, f"extra did not register: {registered!r}")
    try:
        removed = _object(anti_server, "remove_project_tool", {"name": "extra"}, "remove extra")
        if removed.get("status") != "success":
            _fail(anti_server, f"remove extra was {removed!r}")
        text = _error(anti_server, "remove_project_tool", {"name": "extra"}, "remove extra again")
        _specific(anti_server, text, "Project 'extra' not found", (), "remove extra again")
    finally:
        anti_server.call("remove_project_tool", {"name": "extra"})
    listed = _values(_ok(anti_server, "list_projects_tool", {}, "list after remove"))
    names = {item.get("name") for item in listed if isinstance(item, dict)}
    if "extra" in names or PROJECT not in names:
        _fail(anti_server, f"projects after remove were {names!r}")


def test_undetectable_language_is_not_a_missing_file(anti_server: _AntiServer) -> None:
    """app.xml has no grammar mapping. That is not a missing file, and app.py still parses."""
    for name, arguments in (
        ("get_ast", {"project": PROJECT, "path": "app.xml", "max_depth": 0}),
        ("get_node_at_position", {"project": PROJECT, "path": "app.xml", "row": 0, "column": 0}),
        ("get_enclosing_scope", {"project": PROJECT, "path": "app.xml", "row": 0, "column": 0}),
        ("get_symbols", {"project": PROJECT, "file_path": "app.xml"}),
        ("get_dependencies", {"project": PROJECT, "file_path": "app.xml"}),
    ):
        text = _error(anti_server, name, arguments, name)
        _specific(anti_server, text, "Could not detect language for app.xml", ("File not found", "No such file"), name)
    parsed = _object(
        anti_server,
        "get_ast",
        {"project": PROJECT, "path": "app.py", "max_depth": 0, "include_text": False},
        "app.py ast",
    )
    tree = parsed.get("tree")
    if parsed.get("language") != "python" or not isinstance(tree, dict) or tree.get("has_error") is not False:
        _fail(anti_server, f"app.py did not parse cleanly: {parsed!r}")


def test_get_ast_missing_file_is_not_a_language_error(anti_server: _AntiServer) -> None:
    """A missing Python file is an absent file, not an unknown language."""
    text = _error(
        anti_server,
        "get_ast",
        {"project": PROJECT, "path": "missing.py", "language": "python", "max_depth": 0},
        "missing ast",
    )
    _specific(anti_server, text, "No such file", ("Could not detect language",), "missing ast")


def test_unknown_project_is_not_an_empty_result(anti_server: _AntiServer) -> None:
    """An unknown project is not an empty file list or a missing file."""
    for name, arguments in (
        ("list_files", {"project": "missing-project"}),
        ("get_file", {"project": "missing-project", "path": "app.py"}),
        ("clear_cache", {"project": "missing-project", "file_path": "app.py"}),
        ("analyze_project", {"project": "missing-project"}),
    ):
        text = _error(anti_server, name, arguments, name)
        _specific(anti_server, text, "Project 'missing-project' not found", ("File not found",), name)
    files = _values(_ok(anti_server, "list_files", {"project": PROJECT}, "list anti"))
    if "app.py" not in files:
        _fail(anti_server, f"anti project files were {files!r}")


def test_configure_missing_file_is_not_applied(anti_server: _AntiServer) -> None:
    """A missing config file is an error. A cache update still returns the setting."""
    missing = anti_server.project.parent / "missing.yaml"
    text = _error(anti_server, "configure", {"config_path": str(missing)}, "missing config")
    _specific(anti_server, text, "Config file does not exist", (), "missing config")
    configured = _object(anti_server, "configure", {"cache_enabled": True}, "cache on")
    cache = configured.get("cache")
    if not isinstance(cache, dict) or cache.get("enabled") is not True:
        _fail(anti_server, f"configure did not report cache enabled: {configured!r}")


def test_get_node_types_unknown_language_is_not_python(anti_server: _AntiServer) -> None:
    """An unknown language has no Python node descriptions."""
    unknown = _object(anti_server, "get_node_types", {"language": "not-a-language"}, "unknown types")
    if unknown:
        _fail(anti_server, f"unknown language had node types: {unknown!r}")
    python_types = _object(anti_server, "get_node_types", {"language": "python"}, "python types")
    if "function_definition" not in python_types:
        _fail(anti_server, f"python node types were {python_types!r}")
