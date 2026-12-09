"""Smokes for bugs a client session cannot see.

Each test names the bug and the assertion that catches it. Helpers are copied
here so this file does not import another tests module.
"""

import contextlib
import json
import os
import socket
import subprocess
import sys
import tempfile
from importlib import metadata
from pathlib import Path
from types import SimpleNamespace
from typing import Any
from unittest.mock import Mock

import pytest
from tree_sitter import Query, QueryCursor
from tree_sitter_language_pack import DownloadError
from tree_sitter_language_pack import get_language as pack_get_language
from tree_sitter_language_pack import get_parser as pack_get_parser

from mcp_server_tree_sitter.api import (
    clear_cache_for,
    get_language_registry,
    get_project_registry,
    get_tree_cache,
    register_project,
    remove_project,
)
from mcp_server_tree_sitter.cache.content_cache import ContentCache, _PackVersion
from mcp_server_tree_sitter.di import get_container
from mcp_server_tree_sitter.exceptions import LanguageNotFoundError, ProjectError, SecurityError
from mcp_server_tree_sitter.language import installed, registry
from mcp_server_tree_sitter.language.query_templates import get_query_template
from mcp_server_tree_sitter.language.registry import LanguageRegistry
from mcp_server_tree_sitter.language.templates import QUERY_TEMPLATES
from mcp_server_tree_sitter.models.project import Project
from mcp_server_tree_sitter.server import _prepare_unix_socket
from mcp_server_tree_sitter.tools import analysis as analysis_module
from mcp_server_tree_sitter.tools import search as search_mod
from mcp_server_tree_sitter.tools.analysis import extract_symbols, find_dependencies
from mcp_server_tree_sitter.tools.ast_operations import get_enclosing_scope
from mcp_server_tree_sitter.tools.search import find_similar_code, query_code, search_text
from mcp_server_tree_sitter.utils.path import normalize_path
from mcp_server_tree_sitter.utils.tree_sitter_helpers import parse_with_cached_tree

# APL templates are registered, but the language is not in the language-pack manifest.

UNLOADABLE = {"apl"}

TSX_SOURCE = """function greet(name: string) {
  return <div>{name}</div>;
}
"""

JSX = 'export const A = () => <div className="x" />\n'


def _isolate_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    """Reset discovery caches so a stubbed distribution list is what the registry sees."""
    monkeypatch.setattr(installed._Discovery, "found", None)
    monkeypatch.setattr(installed, "_load_cache", {})
    monkeypatch.setattr(installed, "_scm_cache", {})
    monkeypatch.setattr(installed, "_distributions", list)


def _discover(monkeypatch: pytest.MonkeyPatch, *names: str) -> None:
    """Present the named distributions as installed grammars without importing them."""
    found = [SimpleNamespace(metadata={"Name": name}) for name in names]
    monkeypatch.setattr(installed, "_distributions", lambda: found)


def test_loader_crash_is_not_absence(monkeypatch: pytest.MonkeyPatch) -> None:
    """A pack crash is not a missing language.

    Bug: language/registry.py:38-48 `_pack_miss` treats LookupError and
    PackLanguageNotFoundError as absence, a PackDownloadError as absence only
    when the grammar id is unknown, and any other error as not absence.
    The id passed to pack_has_language is the grammar id, not the public name.

    Assertion: a non-download RuntimeError from pack_get_language raises from
    get_language and is_language_available. An unknown PackDownloadError raises
    LanguageNotFoundError and is_language_available is False. A PackDownloadError
    for css_modules raises DownloadError, and pack_has_language was called with css.
    """
    monkeypatch.setattr(registry, "pack_get_language", Mock(side_effect=RuntimeError("grammar crash")))
    languages = registry.LanguageRegistry()
    with pytest.raises(RuntimeError):
        languages.get_language("python")
    with pytest.raises(RuntimeError):
        languages.is_language_available("python")

    monkeypatch.setattr(
        registry,
        "pack_get_language",
        Mock(side_effect=DownloadError("not in the download manifest")),
    )
    unknown = Mock(return_value=False)
    monkeypatch.setattr(registry, "pack_has_language", unknown)
    languages = registry.LanguageRegistry()
    with pytest.raises(LanguageNotFoundError):
        languages.get_language("not_a_language_zzz")
    assert languages.is_language_available("not_a_language_zzz") is False
    unknown.assert_called_with("not_a_language_zzz")

    monkeypatch.setattr(registry, "pack_get_language", Mock(side_effect=DownloadError("download failed")))
    known = Mock(return_value=True)
    monkeypatch.setattr(registry, "pack_has_language", known)
    languages = registry.LanguageRegistry()
    with pytest.raises(DownloadError):
        languages.is_language_available("css_modules")
    known.assert_called_with("css")


def test_installed_crash_falls_back_to_pack(monkeypatch: pytest.MonkeyPatch) -> None:
    """An installed-grammar crash falls back to the pack instead of looking missing.

    Bug: language/registry.py get_language must try the pack after
    load_installed_language raises, and must not report that crash as absence.

    Assertion: with prefer_installed_grammars, a RuntimeError from the installed
    loader still makes is_language_available True and get_language return the pack
    object, and pack_get_language was called with python.
    """
    _isolate_installed(monkeypatch)
    _discover(monkeypatch, "tree-sitter-python")
    language = object()
    monkeypatch.setattr(installed, "load_installed_language", Mock(side_effect=RuntimeError("installed crash")))
    pack = Mock(return_value=language)
    monkeypatch.setattr(registry, "pack_get_language", pack)
    languages = registry.LanguageRegistry(prefer_installed_grammars=True)
    assert languages.is_language_available("python") is True
    assert languages.get_language("python") is language
    pack.assert_called_with("python")


def _analysis_project(source: str) -> tuple[tempfile.TemporaryDirectory[str], Project, Any]:
    """Write sample.py under a temp root and return the project the analysis tools expect."""
    container = get_container()
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    (root / "sample.py").write_text(source)
    return tmp, Project("analysis-ranges", root), container.language_registry


def test_symbol_read_error_fails_the_call(monkeypatch: pytest.MonkeyPatch) -> None:
    """A symbol-node read error is not cached as a successful short list.

    Bug: tools/analysis.py extract_symbols must raise when get_node_text fails,
    and must not store that failure as a symbol result.

    Assertion: the call raises ValueError whose cause is RuntimeError. After the
    fault is removed, hello_symbol_read_error_probe is in the function names.
    A second call is not asserted to still raise.
    """
    source = "def hello_symbol_read_error_probe():\n    return 1\n"
    tmp, project, language_registry = _analysis_project(source)

    def unreadable(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("unreadable node")

    monkeypatch.setattr("mcp_server_tree_sitter.tools.analysis.get_node_text", unreadable)
    try:
        with pytest.raises(ValueError, match="Error extracting symbols") as extracted:
            extract_symbols(project, "sample.py", language_registry)
        assert isinstance(extracted.value.__cause__, RuntimeError)
        monkeypatch.undo()
        symbols = extract_symbols(project, "sample.py", language_registry)
    finally:
        tmp.cleanup()

    names = [item["name"] for item in symbols["functions"]]
    assert "hello_symbol_read_error_probe" in names


def test_import_read_error_fails_the_call(monkeypatch: pytest.MonkeyPatch) -> None:
    """An import-node read error is not cached as a successful short list.

    Bug: tools/analysis.py find_dependencies must raise when get_node_text fails,
    and must not store that failure as a dependency result.

    Assertion: the call raises ValueError whose cause is RuntimeError. After the
    fault is removed, os is in the module list. A second call is not asserted to
    still raise.
    """
    source = "import os  # import-read-error-probe-7f3a\n"
    tmp, project, language_registry = _analysis_project(source)

    def unreadable(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("unreadable node")

    monkeypatch.setattr("mcp_server_tree_sitter.tools.analysis.get_node_text", unreadable)
    try:
        with pytest.raises(ValueError, match="Error finding dependencies") as found:
            find_dependencies(project, "sample.py", language_registry)
        assert isinstance(found.value.__cause__, RuntimeError)
        monkeypatch.undo()
        dependencies = find_dependencies(project, "sample.py", language_registry)
    finally:
        tmp.cleanup()

    assert "os" in dependencies["module"]


def test_project_query_does_not_hide_a_programming_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A programming error during a project query propagates.

    Bug: tools/search.py used to catch every exception in the project-wide loop
    and report that file as having no matches. Only SecurityError and QueryError
    are skipped.

    Assertion: parse_source raising RuntimeError("boom") makes query_code raise
    RuntimeError("boom").
    """
    (tmp_path / "a.py").write_text("def alpha():\n    return 1\n")
    (tmp_path / "b.py").write_text("def beta():\n    return 2\n")
    proj = Project("query-code", tmp_path)
    container = get_container()

    def boom(*_args: object, **_kwargs: object) -> None:
        raise RuntimeError("boom")

    monkeypatch.setattr(search_mod, "parse_source", boom)
    with pytest.raises(RuntimeError, match="boom"):
        query_code(proj, "(identifier) @id", container.language_registry, container.tree_cache, language="python")


def test_text_search_does_not_hide_a_programming_error(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A programming error during a text search propagates.

    Bug: tools/search.py search_text caught Exception and skipped the file, so a
    crash looked like no matches. An unreadable file is still skipped.

    Assertion: validate_file_access raising RuntimeError("search crashed") makes
    search_text raise RuntimeError("search crashed").
    """
    (tmp_path / "a.txt").write_text("secret\n", encoding="utf-8")
    project = Project("text", tmp_path)

    def boom(path: Path, root: Path) -> None:
        del path, root
        raise RuntimeError("search crashed")

    monkeypatch.setattr("mcp_server_tree_sitter.tools.search.validate_file_access", boom)
    with pytest.raises(RuntimeError, match="search crashed"):
        search_text(project, "secret")


def test_find_similar_skips_only_security_errors(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """find_similar_code skips only SecurityError.

    Bug: tools/search.py find_similar_code must skip a denied file and must not
    swallow any other error from that check.

    Assertion: the result set is the file that was not denied. The comparison is
    parenthesized, so it still checks the set when the first file is not a.py.
    A later RuntimeError("parse crashed") propagates.
    """
    (tmp_path / "a.py").write_text("def greet(name):\n    return name\n", encoding="utf-8")
    (tmp_path / "b.py").write_text("def greet(name):\n    return name\n", encoding="utf-8")
    project = Project("sim", tmp_path)
    language_registry = get_container().language_registry
    cache = get_container().tree_cache
    seen: list[str] = []

    def deny_first(path: Path, root: Path) -> None:
        del root
        seen.append(path.name)
        if len(seen) == 1:
            raise SecurityError("denied")

    monkeypatch.setattr("mcp_server_tree_sitter.tools.search.validate_file_access", deny_first)
    snippet = "def greet(name):\n    return name\n"
    results = find_similar_code(project, snippet, language_registry, cache, language="python")
    assert results
    assert {row["file"] for row in results} == ({"b.py"} if seen[0] == "a.py" else {"a.py"})

    def boom(path: Path, root: Path) -> None:
        del path, root
        raise RuntimeError("parse crashed")

    monkeypatch.setattr("mcp_server_tree_sitter.tools.search.validate_file_access", boom)
    with pytest.raises(RuntimeError, match="parse crashed"):
        find_similar_code(project, snippet, language_registry, cache, language="python")


def test_content_cache_skips_a_failed_pack_version(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A failed pack-version lookup is not stored.

    Bug: cache/content_cache.py must not remember a failed version lookup and
    must not write a result when the version cannot be read.

    Assertion: get is a miss, put writes no file beside the source, and
    _PackVersion.value stays None.
    """
    previous = _PackVersion.value
    _PackVersion.value = None

    def boom(name: str) -> str:
        raise metadata.PackageNotFoundError(name)

    monkeypatch.setattr(metadata, "version", boom)
    cache = ContentCache(root=tmp_path, enabled=True)
    source = tmp_path / "a.py"
    source.write_text("x = 1\n", encoding="utf-8")
    try:
        assert cache.get(source, "complexity", "python", "id", source_bytes=b"x = 1\n") is None
        cache.put(b"x = 1\n", "complexity", "python", "id", {"ok": True})
        assert list(tmp_path.rglob("*")) == [source]
        assert _PackVersion.value is None
    finally:
        _PackVersion.value = previous


def _result_files(root: Path) -> list[Path]:
    """Return stored result files under a content-cache root, ignoring lock and trim files."""
    version = root / "v1"
    if not version.is_dir():
        return []
    found: list[Path] = []
    for shard in version.iterdir():
        if not shard.is_dir() or len(shard.name) != 2:
            continue
        found.extend(
            entry
            for entry in shard.iterdir()
            if entry.is_file() and not entry.name.startswith(".") and len(entry.name) == 64
        )
    return found


def test_corrupt_entry_is_a_miss(tmp_path: Path) -> None:
    """A corrupt content-cache entry is a miss.

    Bug: cache/content_cache.py must treat a result that is not JSON as a miss,
    not as a stored success and not as a crash.

    Assertion: after the stored file is overwritten with not-json, get returns None.
    """
    cache = ContentCache(root=tmp_path)
    source = tmp_path / "a.py"
    source.write_text("def alpha():\n    return 1\n", encoding="utf-8")
    cache.put(source.read_bytes(), "symbols", "python", "ident", {"name": "alpha"})
    entry = _result_files(tmp_path)[0]
    entry.write_text("not-json", encoding="utf-8")
    assert cache.get(source, "symbols", "python", "ident") is None


def test_store_uses_the_parsed_bytes_when_the_path_changes(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Parsed bytes stay with the source that was parsed.

    Bug: tools/analysis.py must store the bytes it parsed. Replacing the path
    after the parse must not make that stored result look like the replacement.

    Assertion: the entry read with the original bytes is alpha. The entry read
    without those bytes, after the path was replaced, is beta.
    """
    project_dir = tmp_path / "proj"
    project_dir.mkdir()
    source = project_dir / "demo.py"
    original = "def alpha():\n    return 1\n"
    replacement = "def beta():\n    return 2\n"
    source.write_text(original, encoding="utf-8")
    project = Project("parsed-bytes", project_dir)
    language_registry = get_container().language_registry
    real_parse = analysis_module.parse_with_cached_tree

    def replace_after_parse(path: Path, language: str, language_obj: Any, tree_cache: Any = None) -> tuple[Any, bytes]:
        tree, parsed = real_parse(path, language, language_obj, tree_cache)
        Path(path).write_text(replacement, encoding="utf-8")
        return tree, parsed

    monkeypatch.setattr(analysis_module, "parse_with_cached_tree", replace_after_parse)
    first = extract_symbols(project, "demo.py", language_registry)
    assert [item["name"] for item in first["functions"]] == ["alpha"]

    monkeypatch.setattr(analysis_module, "parse_with_cached_tree", real_parse)
    second = extract_symbols(project, "demo.py", language_registry)
    assert [item["name"] for item in second["functions"]] == ["beta"]

    symbol_types = ["functions", "classes", "imports"]
    queries = {}
    for symbol_type in symbol_types:
        template = get_query_template("python", symbol_type)
        if template:
            queries[symbol_type] = template
    identity = analysis_module._symbol_identity("python", language_registry, symbol_types, False, queries)
    cache = get_container().content_cache
    stored = cache.get(source, "symbols", "python", identity, original.encode())
    assert stored is not None
    assert [item["name"] for item in stored["functions"]] == ["alpha"]
    current = cache.get(source, "symbols", "python", identity)
    assert current is not None
    assert [item["name"] for item in current["functions"]] == ["beta"]


def test_second_process_reuses_derived_results(tmp_path: Path) -> None:
    """A second process reuses a derived result and does not reuse another operation's entry.

    Bug: cache/content_cache.py must hand the next process the stored symbols,
    dependencies, and complexity, and must not satisfy one operation from a
    different operation's file.

    Assertion: the child parses zero times, records 3 hits, 0 misses, and 1
    content read, and returns equal symbols, dependencies, and complexity.
    The result-file set does not grow.
    """
    project_dir = tmp_path / "proj"
    project_dir.mkdir()
    source = project_dir / "demo.py"
    source.write_text(
        "import os\n\ndef greet(name):\n    if name:\n        return name\n    return os.name\n",
        encoding="utf-8",
    )
    project = Project("content-cache-demo", project_dir)
    language_registry = get_container().language_registry
    cache_root = get_container().content_cache._resolve_root()
    before = set(_result_files(cache_root))

    symbols = extract_symbols(project, "demo.py", language_registry)
    dependencies = find_dependencies(project, "demo.py", language_registry)
    complexity = analysis_module.analyze_code_complexity(project, "demo.py", language_registry)
    added = set(_result_files(cache_root)) - before
    # symbols, dependencies, and complexity. Complexity does not write a second symbol entry.
    assert len(added) == 3
    assert any(item["name"] == "greet" for item in symbols["functions"])

    env = os.environ.copy()
    env["MCP_TS_LOG_LEVEL"] = "ERROR"
    env["MCP_TS_CONTENT_CACHE_PROJECT"] = str(project_dir)
    completed = subprocess.run(
        [
            sys.executable,
            "-c",
            """
import json
import os
from pathlib import Path

from mcp_server_tree_sitter.di import get_container
from mcp_server_tree_sitter.models.project import Project
from mcp_server_tree_sitter.tools import analysis

parses = {"n": 0}
original = analysis.parse_with_cached_tree

def wrapped(*args, **kwargs):
    parses["n"] += 1
    return original(*args, **kwargs)

analysis.parse_with_cached_tree = wrapped
project = Project("content-cache-demo", Path(os.environ["MCP_TS_CONTENT_CACHE_PROJECT"]))
registry = get_container().language_registry
symbols = analysis.extract_symbols(project, "demo.py", registry)
dependencies = analysis.find_dependencies(project, "demo.py", registry)
complexity = analysis.analyze_code_complexity(project, "demo.py", registry)
cache = get_container().content_cache
print(json.dumps({
    "parses": parses["n"],
    "hits": cache.hits,
    "misses": cache.misses,
    "reads": cache.content_reads,
    "symbols": symbols,
    "dependencies": dependencies,
    "complexity": complexity,
}))
""",
        ],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    payload = json.loads(completed.stdout.strip().splitlines()[-1])
    assert payload["parses"] == 0
    assert payload["hits"] == 3
    assert payload["misses"] == 0
    assert payload["reads"] == 1
    assert payload["symbols"] == json.loads(json.dumps(symbols))
    assert payload["dependencies"] == json.loads(json.dumps(dependencies))
    assert payload["complexity"] == json.loads(json.dumps(complexity))
    assert set(_result_files(cache_root)) - before == added


def test_prepare_unix_socket_refuses_a_live_listener(tmp_path: Path) -> None:
    """A live Unix socket is not unlinked.

    Bug: server.py _prepare_unix_socket removes a stale socket file and must
    leave a socket another process is accepting on in place.

    Assertion: _prepare_unix_socket raises ValueError matching "already in use",
    the path is still a socket, and a client can connect to it.
    """
    path = tmp_path / "live.sock"
    listener = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    listener.bind(str(path))
    listener.listen(5)
    try:
        with pytest.raises(ValueError, match="already in use"):
            _prepare_unix_socket(str(path))

        assert path.is_socket()
        client = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        client.settimeout(1)
        client.connect(str(path))
        client.close()
    finally:
        listener.close()


def test_every_template_compiles() -> None:
    """Every bundled query template compiles.

    Bug: a template that does not compile against its grammar ships a query
    the server cannot run. css_modules and scss_modules alias to css and scss.

    Assertion: every QUERY_TEMPLATES entry loads and compiles, and the only
    unloadable language is apl.
    """
    languages = LanguageRegistry()
    unloadable = set()
    for language in sorted(QUERY_TEMPLATES):
        try:
            language_obj = languages.get_language(language)
        except Exception as exc:
            unloadable.add(language)
            if language not in UNLOADABLE:
                raise AssertionError(f"{language} failed to load: {exc}") from exc
            continue
        for name, source in QUERY_TEMPLATES[language].items():
            try:
                Query(language_obj, source)
            except Exception as exc:
                raise AssertionError(f"{language}.{name} failed to compile: {exc}") from exc
    assert unloadable == UNLOADABLE


def _captures(language: str, source: str, template_names: list[str]) -> dict[str, set[str]]:
    """Return capture name to matched texts for the named templates."""
    language_obj = pack_get_language(language)
    tree = pack_get_parser(language).parse(source.encode())
    found: dict[str, set[str]] = {}
    for name in template_names:
        query = Query(language_obj, QUERY_TEMPLATES[language][name])
        for capture, nodes in QueryCursor(query).captures(tree.root_node).items():
            found.setdefault(capture, set()).update(node.text.decode() for node in nodes if node.text is not None)
    return found


def test_typescript_import_captures() -> None:
    """TypeScript import captures include the name behind import_clause.

    Bug: AGENTS.md:65. An import needs an import_clause between import_statement
    and named_imports. A template that skips that node captures no import name.

    Assertion: import.name is Client, Sources, and path, and import.alias is Javelin.
    """
    source = (
        "import { Client as Javelin } from 'javelin';\n"
        "import Sources from './audio/Sources';\n"
        "import path = require('path');\n"
    )
    found = _captures("typescript", source, ["imports"])
    assert found["import.name"] == {"Client", "Sources", "path"}
    assert found["import.alias"] == {"Javelin"}


def _register(tmp_path: Path, name: str, filename: str, source: str) -> str:
    """Register a temp project and return the file path relative to its root."""
    file_path = tmp_path / filename
    file_path.write_text(source)
    registered = register_project(path=str(tmp_path), name=name)
    return os.path.relpath(file_path, registered["root_path"])


def _find(source: str, needle: str) -> tuple[int, int]:
    """Return the 0-based row and byte column of needle in source."""
    data = source.encode()
    start = data.find(needle.encode())
    assert start >= 0, needle
    row = data.count(b"\n", 0, start)
    line_start = data.rfind(b"\n", 0, start) + 1
    return row, start - line_start


def _at(project: str, path: str, source: str, needle: str) -> dict[str, Any] | None:
    """Return the enclosing scope at needle."""
    row, column = _find(source, needle)
    return get_enclosing_scope(
        get_project_registry().get_project(project),
        path,
        row,
        column,
        get_language_registry(),
        get_tree_cache(),
    )


def test_tsx_function_is_a_function_scope(tmp_path: Path) -> None:
    """A function in a TSX file is a function scope, not the module.

    Bug: get_enclosing_scope on a TSX function used to report the module.

    Assertion: the cursor on return in greet is kind function, type
    function_declaration, and name greet.
    """
    project = "scope-tsx"
    path = _register(tmp_path, project, "view.tsx", TSX_SOURCE)
    scope = _at(project, path, TSX_SOURCE, "return")
    assert scope is not None
    assert scope["kind"] == "function"
    assert scope["type"] == "function_declaration"
    assert scope["name"] == "greet"


def _child_types(node: Any) -> list[str]:
    """Return the types of a node's children."""
    types = []
    child_count = node.child_count
    for index in range(child_count):
        child = node.child(index)
        if child is not None:
            types.append(child.type)
    return types


def test_tsx_parses_jsx_that_typescript_marks_as_error() -> None:
    """JSX that TypeScript marks as an error parses as TSX.

    Bug: the same JSX source is a program under tsx and an ERROR under typescript.

    Assertion: the tsx parse has no error and no ERROR child. The typescript
    parse has an error and an ERROR child.
    """
    languages = LanguageRegistry()
    tsx_root = languages.get_parser("tsx").parse(JSX.encode()).root_node
    typescript_root = languages.get_parser("typescript").parse(JSX.encode()).root_node

    assert tsx_root.has_error is False
    assert "ERROR" not in _child_types(tsx_root)
    assert typescript_root.has_error is True
    assert "ERROR" in _child_types(typescript_root)


def test_project_clear_keeps_the_other_project_caches(tmp_path: Path) -> None:
    """A project clear drops that root and does not drop a sibling or a missing name.

    Bug: clear_cache(project=...) with no file path used to drop every tree and
    every stat note, including a sibling whose name starts with the cleared root,
    and a missing name did that too.

    Assertion: foo and foobar roots are the registered directories. After clearing
    foo, foobar's tree remains and its stat note does not re-read. foo's tree is
    gone and its next get reads. A missing name raises ProjectError and foobar's
    tree remains.
    """
    foo_dir = tmp_path / "foo"
    bar_dir = tmp_path / "foobar"
    foo_dir.mkdir()
    bar_dir.mkdir()
    source = "def greet(name):\n    return name\n"
    (foo_dir / "a.py").write_text(source, encoding="utf-8")
    (bar_dir / "a.py").write_text(source, encoding="utf-8")
    foo_name = "issue4-foo"
    bar_name = "issue4-foobar"
    registry = get_project_registry()
    try:
        foo = registry.register_project(foo_name, str(foo_dir))
        bar = registry.register_project(bar_name, str(bar_dir))
        assert foo.root_path == normalize_path(foo_dir)
        assert bar.root_path == normalize_path(bar_dir)
        language = get_language_registry().get_language("python")
        foo_path = foo.get_file_path("a.py")
        bar_path = bar.get_file_path("a.py")
        parse_with_cached_tree(foo_path, "python", language)
        parse_with_cached_tree(bar_path, "python", language)
        tree_cache = get_tree_cache()
        cache = get_container().content_cache
        assert tree_cache.get(foo_path, "python") is not None
        assert tree_cache.get(bar_path, "python") is not None
        cache.get(foo_path, "symbols", "python", "issue4-note")
        cache.get(bar_path, "symbols", "python", "issue4-note")

        clear_cache_for(registry, tree_cache, cache, foo_name)

        assert tree_cache.get(bar_path, "python") is not None
        reads = cache.content_reads
        cache.get(bar_path, "symbols", "python", "issue4-note")
        assert cache.content_reads == reads
        assert tree_cache.get(foo_path, "python") is None
        cache.get(foo_path, "symbols", "python", "issue4-note")
        assert cache.content_reads == reads + 1

        with pytest.raises(ProjectError, match="Project 'no-such-project' not found"):
            clear_cache_for(registry, tree_cache, cache, "no-such-project")
        assert tree_cache.get(bar_path, "python") is not None
    finally:
        for name in (foo_name, bar_name):
            with contextlib.suppress(ProjectError):
                remove_project(name)
