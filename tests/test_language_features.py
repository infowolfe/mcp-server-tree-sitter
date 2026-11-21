"""One stdio client, one test per discovered language.

Discovery is the directory tests/fixtures/language_features/<language>/. A new
language directory is a new test, and every file in that directory is part of
it. A grammar that does not load fails the test. It is not a skip.

The parse test requires a clean tree and every emittable grammar kind. An
emittable kind is a distinct named, visible node kind. ``node_kind_is_supertype``
is not a filter: this tree-sitter binding reports every named kind as a
supertype. Kinds the grammar names but never emits are listed in
``_UNEMITTIBLE``.

``test_parse_failure`` is the other side. tests/fixtures/parse_failures/ must
name the same languages. Each file there is intentionally invalid, and the
server must report ``has_error``. The same test then parses a repair of that
file. A grammar that flags every input fails the repair. Markdown's block
grammar accepts malformed CommonMark; its fixture is a NUL, which is an input
that produces an ERROR node.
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
from typing import TextIO

import pytest
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from tree_sitter_language_pack import get_language

SRC = Path(__file__).resolve().parent.parent / "src"
SMOKE_CONFIG = Path(__file__).resolve().parent / "fixtures" / "smoke_config.yaml"
FEATURE_ROOT = Path(__file__).resolve().parent / "fixtures" / "language_features"
FAILURE_ROOT = Path(__file__).resolve().parent / "fixtures" / "parse_failures"
SERVER_ARGS = ["-m", "mcp_server_tree_sitter.server"]
READ_TIMEOUT = timedelta(seconds=120)
_TOOLING = {"compile_flags.txt"}
_JUNK_PARTS = {"__pycache__"}
_JUNK_SUFFIXES = {".pyc", ".pyo", ".dump"}
# Named, visible kinds the grammar never emits. A produced kind is removed from
# this set; a kind the grammar no longer has is a stale entry and fails the test.
_UNEMITTIBLE = {
    "csharp": frozenset({"var_pattern"}),
    "dart": frozenset({"constructor_invocation"}),
    "haskell": frozenset({"error_sentinel"}),
    "objc": frozenset({"preproc_undef"}),
    "php": frozenset({"sentinel_error"}),
    "scala": frozenset({"error_sentinel"}),
    "swift": frozenset({"raw_str_continuing_indicator"}),
    "typescript": frozenset({"jsx_text"}),
    "yaml": frozenset({"timestamp_scalar"}),
}
# A clean repair of each broken file. A sticky has_error would fail these.
_REPAIRS = {
    "bash/missing_fi.sh": "if true; then\n  echo hi\nfi\n",
    "clojure/unclosed_list.clj": "(defn greet [name]\n  name)\n",
    "cpp/unclosed_call.cpp": "int main() {\n  return 0;\n}\n",
    "csharp/unclosed_call.cs": "class App {\n  void Greet() {\n  }\n}\n",
    "css/empty_value.css": "a {\n  color: 1;\n}\n",
    "c/unclosed_call.c": "int main() {\n  return 0;\n}\n",
    "dart/unclosed_block.dart": "void greet() {\n  return;\n}\n",
    "elixir/unclosed_call.ex": "defmodule App do\n  def greet() do\n  end\nend\n",
    "elm/unclosed_exposing.elm": "module App exposing (greet)\n\ngreet = 1\n",
    "go/unclosed_call.go": "package main\nfunc greet() {\n}\n",
    "haskell/incomplete_binding.hs": "module App where\ngreet = 1\n",
    "html/unclosed_tag.html": "<div>\n  <p>broken</p>\n</div>\n",
    "javascript/unclosed_call.js": "function greet() {\n  return 1;\n}\n",
    "java/unclosed_call.java": "class App {\n  void greet() {\n  }\n}\n",
    "json/missing_value.json": '{ "name": 1 }\n',
    "julia/unclosed_call.jl": "function greet()\n  return 1\nend\n",
    "kotlin/unclosed_call.kt": "fun greet() {\n}\n",
    "lua/unclosed_call.lua": "function greet()\n  return 1\nend\n",
    "markdown/nul.md": "hello\n",
    "objc/missing_end.m": "@interface Greeter\n- (void)greet;\n@end\n",
    "ocaml/incomplete_binding.ml": "let greet = 1\n",
    "php/unclosed_call.php": "<?php\nfunction greet() {\n}\n",
    "proto/broken_syntax.proto": 'syntax = "proto3";\n',
    "python/unclosed_def.py": "def greet():\n    return 1\n",
    "ruby/missing_end.rb": "def greet\n  return 1\nend\n",
    "rust/unclosed_call.rs": "fn greet() {\n}\n",
    "scala/unclosed_def.scala": "def greet() = 1\n",
    "scss/empty_value.scss": "a {\n  color: 1;\n}\n",
    "sql/unclosed_table.sql": "CREATE TABLE t (id INT);\n",
    "swift/unclosed_call.swift": "func greet() {\n}\n",
    "tsx/unclosed_call.tsx": "function greet() {\n  return <b>x</b>;\n}\n",
    "typescript/unclosed_call.ts": "function greet() {\n  return 1;\n}\n",
    "xml/unclosed_tag.xml": "<root>\n  <item></item>\n</root>\n",
    "yaml/unclosed_string.yaml": 'name: "terminated"\n',
}


def _corpus_files(root: Path) -> list[tuple[str, str]]:
    """Return (language, relative path) for source files under a fixture root.

    A file directly in the root is not a language corpus. Bytecode, crash
    dumps, and caches are not source.
    """
    cases: list[tuple[str, str]] = []
    if not root.is_dir():
        return cases
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(root)
        if len(relative.parts) < 2:
            continue
        if any(part.startswith(".") or part in _JUNK_PARTS for part in relative.parts):
            continue
        if path.name in _TOOLING or path.suffix in _JUNK_SUFFIXES:
            continue
        cases.append((relative.parts[0], relative.as_posix()))
    return cases


def _feature_cases() -> list[tuple[str, str]]:
    """Return (language, project-relative path) for every source file in the corpus."""
    return _corpus_files(FEATURE_ROOT)


def _feature_languages() -> list[tuple[str, tuple[str, ...]]]:
    """Group discovered files by their language directory."""
    grouped: dict[str, list[str]] = {}
    for language, path in _feature_cases():
        grouped.setdefault(language, []).append(path)
    return [(language, tuple(paths)) for language, paths in sorted(grouped.items())]


_LANGUAGES = _feature_languages()
if not _LANGUAGES:
    raise RuntimeError(f"{FEATURE_ROOT} has no source files for the language client to parse")


def _protocol_env() -> dict[str, str]:
    env = {
        key: value
        for key, value in os.environ.items()
        if key != "MCP_TS_CONFIG_PATH" and not key.startswith("MCP_TS_SERVICE")
    }
    env["PYTHONPATH"] = str(SRC)
    env["PYTHONUNBUFFERED"] = "1"
    env["MCP_TS_CONFIG_PATH"] = str(SMOKE_CONFIG)
    env["MCP_TS_CACHE_DIR"] = tempfile.mkdtemp(prefix="mcp-ts-feature-cache-")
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


def _grammar_kinds(language: str) -> set[str]:
    """Return distinct named, visible kinds for one pack grammar."""
    grammar = get_language(language)  # type: ignore[arg-type]
    kinds: set[str] = set()
    for kind_id in range(grammar.node_kind_count):
        if not grammar.node_kind_is_named(kind_id) or not grammar.node_kind_is_visible(kind_id):
            continue
        name = grammar.node_kind_for_id(kind_id)
        if isinstance(name, str):
            kinds.add(name)
    return kinds


class _FeatureServer:
    """Stdio server owned by one task, so startup and shutdown stay on that task."""

    def __init__(self, root: Path = FEATURE_ROOT, project_name: str = "features") -> None:
        self._root = root
        self._project_name = project_name
        self._loop = asyncio.new_event_loop()
        self._started = threading.Event()
        self._session: ClientSession | None = None
        self._errlog: TextIO | None = None
        self._queue: asyncio.Queue[tuple[str, dict[str, object], Future[object]] | None] | None = None
        self.project: Path | None = None
        self._error: BaseException | None = None
        self._thread = threading.Thread(target=self._run, name="mcp-feature-server", daemon=True)
        self._thread.start()
        if not self._started.wait(timeout=60):
            self.close()
            raise RuntimeError("language feature server did not start")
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
        env = _protocol_env()
        tmp = tempfile.mkdtemp(prefix="mcp-ts-features-")
        project = Path(tmp) / "proj"
        shutil.copytree(self._root, project)
        (project / ".git").mkdir()
        self.project = project
        stderr_path = Path(env["MCP_TS_CACHE_DIR"]) / "stderr.txt"
        errlog = stderr_path.open("w", encoding="utf-8")
        self._errlog = errlog
        params = StdioServerParameters(
            command=sys.executable,
            args=[*SERVER_ARGS, "--config", str(SMOKE_CONFIG)],
            env=env,
        )
        queue: asyncio.Queue[tuple[str, dict[str, object], Future[object]] | None] = asyncio.Queue()
        self._queue = queue
        try:
            async with (
                stdio_client(params, errlog=errlog) as (read, write),
                ClientSession(read, write, read_timeout_seconds=READ_TIMEOUT) as session,
            ):
                await session.initialize()
                registered = await session.call_tool(
                    "register_project_tool",
                    {"path": str(project.resolve()), "name": self._project_name},
                )
                if getattr(registered, "isError", None) is True:
                    raise RuntimeError(
                        f"register_project_tool failed: {_content_text(registered)}\n{_stdio_detail(errlog)}"
                    )
                self._session = session
                self._started.set()
                await self._dispatch(session, queue)
        finally:
            errlog.close()
            shutil.rmtree(env["MCP_TS_CACHE_DIR"], ignore_errors=True)
            shutil.rmtree(tmp, ignore_errors=True)

    async def _dispatch(
        self,
        session: ClientSession,
        queue: asyncio.Queue[tuple[str, dict[str, object], Future[object]] | None],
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

    def call(self, name: str, arguments: dict[str, object]) -> object:
        if self._queue is None or self._loop.is_closed():
            raise RuntimeError("language feature server is not running")
        done: Future[object] = Future()
        self._loop.call_soon_threadsafe(self._queue.put_nowait, (name, arguments, done))
        return done.result(timeout=READ_TIMEOUT.total_seconds())

    def detail(self) -> str:
        if self._errlog is None:
            return ""
        return _stdio_detail(self._errlog)

    def write_text(self, relative: str, text: str) -> None:
        """Write one file into the server's project copy."""
        if self.project is None:
            raise RuntimeError("language feature server has no project")
        path = self.project / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def close(self) -> None:
        if self._queue is not None and self._loop.is_running():
            self._loop.call_soon_threadsafe(self._queue.put_nowait, None)
        self._thread.join(timeout=30)


@pytest.fixture(scope="module")
def feature_server() -> object:
    """One server for the corpus. Each language is still its own test."""
    server = _FeatureServer()
    try:
        yield server
    finally:
        server.close()


def _node_types(parsed: dict[str, object], path: str, detail: str) -> set[str]:
    """Return named node types from one get_ast payload."""
    types = parsed.get("node_types")
    if not isinstance(types, list) or not all(isinstance(item, str) for item in types):
        raise AssertionError(f"get_ast {path} did not return node types: {parsed!r}\n--- server output ---\n{detail}")
    return set(types)


def _assert_file_parses(
    feature_server: _FeatureServer,
    language: str,
    path: str,
    project: str = "features",
) -> set[str]:
    """Parse one file through the server and return the named node types it saw."""
    result = feature_server.call(
        "get_ast",
        {
            "project": project,
            "path": path,
            "language": language,
            "max_depth": 0,
            "include_text": False,
            "include_node_types": True,
        },
    )
    detail = feature_server.detail()
    text = _content_text(result)
    if getattr(result, "isError", None) is True:
        raise AssertionError(f"get_ast {path} returned an error: {text}\n--- server output ---\n{detail}")
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise AssertionError(f"get_ast {path} did not return JSON: {text}\n{detail}") from exc
    tree = parsed.get("tree") if isinstance(parsed, dict) else None
    if (
        not isinstance(parsed, dict)
        or parsed.get("language") != language
        or not isinstance(tree, dict)
        or tree.get("has_error") is not False
    ):
        raise AssertionError(
            f"get_ast {path} did not parse cleanly as {language}: {parsed!r}\n--- server output ---\n{detail}"
        )
    return _node_types(parsed, path, detail)


def _assert_kind_coverage(language: str, seen: set[str]) -> None:
    """Fail when the server's parse is missing an emittable kind, or the allowlist is stale."""
    required = _grammar_kinds(language)
    allowed = _UNEMITTIBLE.get(language, frozenset())
    stale = sorted(allowed - required)
    if stale:
        raise AssertionError(f"{language} allowlist names kinds the grammar does not have: {stale}")
    missing = sorted(required - allowed - seen)
    if missing:
        raise AssertionError(f"{language} corpus is missing kinds: {missing}")
    produced = sorted(allowed & seen)
    if produced:
        raise AssertionError(f"{language} produced kinds marked unemittable: {produced}")


@pytest.mark.parametrize(("language", "paths"), _LANGUAGES, ids=[language for language, _ in _LANGUAGES])
def test_language_features_parse(
    feature_server: _FeatureServer,
    language: str,
    paths: tuple[str, ...],
) -> None:
    """The server parses this language cleanly and sees every emittable kind."""
    seen: set[str] = set()
    for path in paths:
        seen.update(_assert_file_parses(feature_server, language, path))
    _assert_kind_coverage(language, seen)


def _failure_languages() -> list[tuple[str, tuple[str, ...]]]:
    """Group broken files by language, and require the feature languages."""
    if not FAILURE_ROOT.is_dir():
        raise RuntimeError(f"{FAILURE_ROOT} is missing")
    grouped: dict[str, list[str]] = {}
    for language, path in _corpus_files(FAILURE_ROOT):
        grouped.setdefault(language, []).append(path)
    languages = [(language, tuple(paths)) for language, paths in sorted(grouped.items())]
    feature = {language for language, _paths in _LANGUAGES}
    failure = {language for language, _paths in languages}
    if feature != failure:
        raise RuntimeError(
            "parse-failure fixtures must cover the feature languages: "
            f"missing={sorted(feature - failure)} extra={sorted(failure - feature)}"
        )
    failure_paths = {path for _language, paths in languages for path in paths}
    if set(_REPAIRS) != failure_paths:
        raise RuntimeError(
            "parse-failure repairs must cover the broken files: "
            f"missing={sorted(failure_paths - set(_REPAIRS))} extra={sorted(set(_REPAIRS) - failure_paths)}"
        )
    return languages


_FAILURES = _failure_languages()


@pytest.fixture(scope="module")
def failure_server() -> object:
    """One server for the broken files. Each language is still its own test."""
    server = _FeatureServer(FAILURE_ROOT, "failures")
    try:
        yield server
    finally:
        server.close()


def _assert_file_fails(server: _FeatureServer, language: str, path: str) -> None:
    """Parse one broken file. A missing grammar is a failure, not a skip."""
    result = server.call(
        "get_ast",
        {
            "project": "failures",
            "path": path,
            "language": language,
            "max_depth": 0,
            "include_text": False,
        },
    )
    detail = server.detail()
    text = _content_text(result)
    if getattr(result, "isError", None) is True:
        raise AssertionError(f"get_ast {path} returned an error: {text}\n--- server output ---\n{detail}")
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError as exc:
        raise AssertionError(f"get_ast {path} did not return JSON: {text}\n{detail}") from exc
    tree = parsed.get("tree") if isinstance(parsed, dict) else None
    if (
        not isinstance(parsed, dict)
        or parsed.get("language") != language
        or not isinstance(tree, dict)
        or tree.get("has_error") is not True
    ):
        raise AssertionError(
            f"get_ast {path} did not report a {language} parse failure: {parsed!r}\n--- server output ---\n{detail}"
        )


@pytest.mark.parametrize(("language", "paths"), _FAILURES, ids=[language for language, _paths in _FAILURES])
def test_parse_failure(
    failure_server: _FeatureServer,
    language: str,
    paths: tuple[str, ...],
) -> None:
    """A broken file is a parse error. Its repair is not, so has_error is not sticky."""
    for path in paths:
        _assert_file_fails(failure_server, language, path)
        repaired = str(Path(path).with_name(f"repaired-{Path(path).stem}{Path(path).suffix}"))
        failure_server.write_text(repaired, _REPAIRS[path])
        _assert_file_parses(failure_server, language, repaired, project="failures")
