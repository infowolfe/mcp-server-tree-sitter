"""Client tests for the MCP server.

One stdio session drives a temp project. Three TCP launches check which port
a fresh process listens on. Neither test binds 127.0.0.1:8765.
"""

import asyncio
import json
import os
import shutil
import signal
import socket
import sys
import tempfile
import time
from datetime import timedelta
from pathlib import Path
from typing import NoReturn, TextIO

import httpx
import pytest
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client
from mcp.client.streamable_http import streamable_http_client

SRC = Path(__file__).resolve().parent.parent / "src"
SMOKE_CONFIG = Path(__file__).resolve().parent / "fixtures" / "smoke_config.yaml"
FORBIDDEN_PORT = 8765
SERVER_ARGS = ["-m", "mcp_server_tree_sitter.server"]
FUNCTION_QUERY = "(function_definition name: (identifier) @name)"
FUNCTION_PARTS_QUERY = "(function_definition name: (identifier) @name body: (block) @body)"
READ_TIMEOUT = timedelta(seconds=45)
START_TIMEOUT_SECONDS = 30.0

APP_SOURCE = """\
def greet(name):
    return name

class App:
    pass

def outer():
    def inner():
        return 1
"""
COMPLEXITY_SOURCE = """\
# note
class Short:
    def method(self):
        if True:
            if False:
                return 1
        return 1

def after():
    def inner():
        if True:
            return 2
    return 2

if __name__ == "__main__":
    after()
"""
SAME_ROW_JS = "class A { m() {} } function outside() {}\n"
ARMS_JAVA = """\
class A {
  int f(int x) {
    if (x > 0) { return 1; }
    return switch (x) { case 1 -> 1; default -> 0; };
  }
}
"""
DEPS_SOURCE = """\
import numpy as np
from os import (
    path as p,
    sep,
)
"""
ALPHA_SOURCE = "def alpha():\n    return 1\n"
BETA_SOURCE = "def beta():\n    return 1\n"


def _scrubbed_env() -> dict[str, str]:
    """Drop inherited config and service overrides, then point at this tree."""
    env = {
        key: value
        for key, value in os.environ.items()
        if key != "MCP_TS_CONFIG_PATH" and not key.startswith("MCP_TS_SERVICE")
    }
    env["PYTHONPATH"] = str(SRC)
    env["PYTHONUNBUFFERED"] = "1"
    return env


def _protocol_env() -> dict[str, str]:
    """Environment for the stdio client server.

    The process loads ``MCP_TS_CONFIG_PATH`` before ``--config``, and
    ``MCP_TS_SERVICE_*`` is applied again after both. Point the path at the
    fixture, drop inherited service overrides, and keep cache files out of
    ``~/.cache/tree-sitter-mcp`` so ``clear_cache`` cannot delete them.
    """
    env = _scrubbed_env()
    env["MCP_TS_CONFIG_PATH"] = str(SMOKE_CONFIG)
    env["MCP_TS_CACHE_DIR"] = tempfile.mkdtemp(prefix="mcp-ts-smoke-cache-")
    return env


def _tcp_env(config_path: Path, cache_dir: Path, service_port: int | None = None) -> dict[str, str]:
    """Scrub like ``_protocol_env``, then set only this launch's variables."""
    env = _scrubbed_env()
    env["MCP_TS_CONFIG_PATH"] = str(config_path)
    env["MCP_TS_CACHE_DIR"] = str(cache_dir)
    if service_port is not None:
        env["MCP_TS_SERVICE_PORT"] = str(service_port)
    return env


def _free_port() -> int:
    """Bind 127.0.0.1:0 and release it. Never return 8765."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port = int(sock.getsockname()[1])
    if port == FORBIDDEN_PORT:
        raise RuntimeError("refusing to use 127.0.0.1:8765")
    return port


def _write_service_yaml(path: Path, port: int) -> None:
    path.write_text(
        "service:\n  server: true\n  host: 127.0.0.1\n  port: " + str(port) + "\n  mount_path: /mcp\n",
        encoding="utf-8",
    )


def _write_project(parent: Path) -> Path:
    """Create ``foo`` and sibling ``foobar``. Return the project directory."""
    foo = parent / "foo"
    foobar = parent / "foobar"
    foo.mkdir()
    foobar.mkdir()
    (foo / "app.py").write_text(APP_SOURCE, encoding="utf-8")
    (foo / "pkg").mkdir()
    (foo / "pkg" / "nested.py").write_text("value = 1\n", encoding="utf-8")
    (foo / "complexity.py").write_text(COMPLEXITY_SOURCE, encoding="utf-8")
    (foo / "deps.py").write_text(DEPS_SOURCE, encoding="utf-8")
    (foo / "secret.txt").write_text("secret-in-project\n", encoding="utf-8")
    (foo / "bad.bin").write_bytes(b"\xff\xfe")
    (foo / ".git").mkdir()
    (foo / ".git" / "only.go").write_text("package only\n", encoding="utf-8")
    (foo / "alpha.py").write_text(ALPHA_SOURCE, encoding="utf-8")
    (foobar / "s.txt").write_text("secret-sibling\n", encoding="utf-8")
    (foo / "same_row.js").write_text(SAME_ROW_JS, encoding="utf-8")
    (foo / "arms.java").write_text(ARMS_JAVA, encoding="utf-8")
    return foo


def _inner_return_cursor(source: str) -> tuple[int, int]:
    lines = source.splitlines()
    row = next(index for index, line in enumerate(lines) if line.strip() == "return 1")
    return row, lines[row].index("return")


def _fail(message: str, detail: str) -> NoReturn:
    raise AssertionError(f"{message}\n--- server output ---\n{detail}")


def _content_text(result: object) -> str:
    blocks = getattr(result, "content", None) or []
    parts: list[str] = []
    for block in blocks:
        text = getattr(block, "text", None)
        parts.append(repr(block) if text is None else text)
    return "\n".join(parts)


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
    """Return every success item.

    A dict tool is one JSON object. A list of dicts is one JSON object per
    content block. A list of strings is raw text, not JSON.
    """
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


def _accepts(port: int) -> bool:
    if port == FORBIDDEN_PORT:
        raise AssertionError("refusing to connect to 127.0.0.1:8765")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.2)
        try:
            sock.connect(("127.0.0.1", port))
        except OSError:
            return False
    return True


def _process_pids(pid: int) -> set[int]:
    found = {pid}
    stack = [pid]
    while stack:
        current = stack.pop()
        task_dir = Path(f"/proc/{current}/task")
        if not task_dir.is_dir():
            continue
        for task in task_dir.iterdir():
            try:
                text = (task / "children").read_text(encoding="utf-8")
            except OSError:
                continue
            for part in text.split():
                child = int(part)
                if child not in found:
                    found.add(child)
                    stack.append(child)
    return found


def _socket_inodes(pid: int) -> set[str]:
    inodes: set[str] = set()
    for owner in _process_pids(pid):
        fd_dir = Path(f"/proc/{owner}/fd")
        if not fd_dir.is_dir():
            continue
        for fd in fd_dir.iterdir():
            try:
                target = os.readlink(fd)
            except OSError:
                continue
            if target.startswith("socket:[") and target.endswith("]"):
                inodes.add(target.removeprefix("socket:[").removesuffix("]"))
    return inodes


def _decode_ip(hex_ip: str) -> str:
    raw = bytes.fromhex(hex_ip)
    if len(raw) == 4:
        return socket.inet_ntoa(raw[::-1])
    words = b"".join(raw[offset : offset + 4][::-1] for offset in range(0, 16, 4))
    return socket.inet_ntop(socket.AF_INET6, words)


def _listening_tcp(pid: int, inodes: set[str]) -> list[tuple[str, int]]:
    """Listening TCP sockets owned by this process.

    ``/proc/<pid>/net/tcp`` is the network namespace, so the user service on
    8765 is in that file. Only inodes from this process's fd table count.
    """
    listeners: list[tuple[str, int]] = []
    for name in ("tcp", "tcp6"):
        path = Path(f"/proc/{pid}/net/{name}")
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines()[1:]:
            fields = line.split()
            local, state, inode = fields[1], fields[3], fields[9]
            if state != "0A" or inode not in inodes:
                continue
            ip_hex, port_hex = local.split(":")
            listeners.append((_decode_ip(ip_hex), int(port_hex, 16)))
    return listeners


def _listening_unix(pid: int, inodes: set[str]) -> list[str]:
    """Unix listeners owned by this process.

    In ``/proc/net/unix`` the Flags field has bit 16 set for a listening socket.
    """
    path = Path(f"/proc/{pid}/net/unix")
    if not path.exists():
        return []
    listeners: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines()[1:]:
        fields = line.split()
        # Num RefCount Protocol Flags Type St Inode Path
        if len(fields) < 7 or fields[6] not in inodes:
            continue
        if int(fields[3], 16) & 0x10000:
            listeners.append(fields[7] if len(fields) > 7 else "")
    return listeners


def _assert_listeners(pid: int, port: int, detail: str, label: str) -> None:
    inodes = _socket_inodes(pid)
    tcp = _listening_tcp(pid, inodes)
    unix = _listening_unix(pid, inodes)
    ports = {item[1] for item in tcp}
    if ("127.0.0.1", port) not in tcp or ports != {port} or unix:
        _fail(f"{label}: expected only 127.0.0.1:{port}; tcp={tcp} unix={unix}", detail)


async def _drain(stream: asyncio.StreamReader | None, sink: bytearray) -> None:
    if stream is None:
        return
    while True:
        chunk = await stream.read(65536)
        if not chunk:
            return
        sink.extend(chunk)


async def _stop_process(proc: asyncio.subprocess.Process) -> None:
    if proc.returncode is not None or proc.pid is None:
        return
    pid = proc.pid
    try:
        leader = os.getpgid(pid) == pid
    except ProcessLookupError:
        return
    if not leader:
        proc.terminate()
    else:
        os.killpg(pid, signal.SIGTERM)
    try:
        await asyncio.wait_for(proc.wait(), 5)
    except TimeoutError:
        if leader:
            try:
                os.killpg(pid, signal.SIGKILL)
            except ProcessLookupError:
                return
        else:
            proc.kill()
        await proc.wait()


class _Captured:
    """Stdout and stderr from one server process."""

    def __init__(self) -> None:
        self.stderr = bytearray()
        self.stdout = bytearray()

    def text(self) -> str:
        err = self.stderr.decode("utf-8", errors="replace")
        out = self.stdout.decode("utf-8", errors="replace")
        return f"--- stderr ---\n{err}--- stdout ---\n{out}"


def _stdio_detail(errlog: TextIO) -> str:
    errlog.flush()
    try:
        return Path(errlog.name).read_text(encoding="utf-8", errors="replace")
    except OSError as exc:
        return f"<stderr unavailable: {exc}>"


def _rewrite_keeping_mtime(path: Path, source: str) -> None:
    before = path.stat()
    path.write_text(source, encoding="utf-8")
    os.utime(path, ns=(before.st_atime_ns, before.st_mtime_ns))


def _remove_tree(path: str) -> None:
    shutil.rmtree(path, ignore_errors=True)


def _proc_exists(pid: int) -> bool:
    return Path(f"/proc/{pid}").exists()


def _require_greet_capture(items: list[object], detail: str) -> None:
    greet = next((item for item in items if isinstance(item, dict) and item.get("text") == "greet"), None)
    if not isinstance(greet, dict) or greet.get("capture") != "name" or "start" in greet:
        _fail(f"compact query did not return greet without a start key: {items!r}", detail)


def _require_compact_captures(items: list[object], detail: str) -> None:
    if not items:
        _fail("project query returned no captures", detail)
    captures: set[object] = set()
    saw_greet = False
    for item in items:
        if not isinstance(item, dict) or "capture" not in item or "text" not in item or "start" in item:
            _fail(f"project query was not compact (tools/search.py:266-267): {items!r}", detail)
        captures.add(item.get("capture"))
        if item.get("text") == "greet":
            saw_greet = True
    if captures != {"name"} or not saw_greet:
        _fail(f"capture_filter did not keep only name (tools/search.py:266): {items!r}", detail)


def _require_secret_scope(hits: list[object], detail: str) -> None:
    blob = json.dumps(hits)
    leaked = "secret-in-project" not in blob or "secret-sibling" in blob or "foobar" in blob or "projbar" in blob
    if leaked:
        _fail(f"find_text leaked a sibling or missed the project secret: {hits!r}", detail)


def _require_python(payload: dict[str, object], label: str, detail: str) -> None:
    available = payload.get("available")
    if not isinstance(available, list) or "python" not in available:
        _fail(f"{label} did not list python: {payload!r}", detail)


def _require_modules(payload: dict[str, object], detail: str) -> None:
    modules = payload.get("module")
    if not isinstance(modules, list):
        _fail(f"dependency modules were {modules!r}", detail)
    leaked = "numpy" not in modules or "os" not in modules or "np" in modules or "p" in modules
    if leaked:
        _fail(f"dependency modules leaked an alias: {modules!r}", detail)


async def _wait_until_listening(proc: asyncio.subprocess.Process, port: int, captured: _Captured, label: str) -> None:
    deadline = time.monotonic() + START_TIMEOUT_SECONDS
    while time.monotonic() < deadline:
        detail = captured.text()
        if proc.returncode is not None:
            _fail(f"{label}: server exited {proc.returncode} before listening on {port}", detail)
        if proc.pid is not None:
            inodes = _socket_inodes(proc.pid)
            tcp = _listening_tcp(proc.pid, inodes)
            unix = _listening_unix(proc.pid, inodes)
            forbidden = any(item[1] == FORBIDDEN_PORT for item in tcp) or unix
            if forbidden:
                _fail(f"{label}: listened on 8765 or a Unix socket before connect: tcp={tcp} unix={unix}", detail)
            if _accepts(port) and ("127.0.0.1", port) in tcp:
                return
        await asyncio.sleep(0.05)
    _fail(f"{label}: 127.0.0.1:{port} did not accept", captured.text())


async def _http_roundtrip(port: int, captured: _Captured, label: str) -> None:
    """Initialize and list languages. Retry only while the HTTP app is not up yet."""
    url = f"http://127.0.0.1:{port}/mcp"
    last_error = "no attempt"
    timeout = httpx.Timeout(5.0)
    async with httpx.AsyncClient(follow_redirects=True, timeout=timeout) as http_client:
        for _attempt in range(12):
            try:
                async with (
                    streamable_http_client(url, http_client=http_client) as (read, write, _session_id),
                    ClientSession(read, write, read_timeout_seconds=READ_TIMEOUT) as session,
                ):
                    await session.initialize()
                    result = await session.call_tool("list_languages", {})
                    payload = _json_object(result, "list_languages", captured.text())
                    _require_python(payload, label, captured.text())
                    return
            except AssertionError:
                raise
            except Exception as exc:
                last_error = f"{type(exc).__name__}: {exc}"
                await asyncio.sleep(0.25)
    _fail(f"{label}: TCP client failed: {last_error}", captured.text())


async def _wait_until_closed(port: int) -> bool:
    for _attempt in range(30):
        if not _accepts(port):
            return True
        await asyncio.sleep(0.1)
    return False


async def _serve(args: list[str], env: dict[str, str], port: int, label: str) -> None:
    if "--config" in args or "--socket" in args:
        raise AssertionError(f"{label}: TCP launch must not pass --config or --socket: {args}")
    if port == FORBIDDEN_PORT:
        raise AssertionError(f"{label}: refusing to connect to 127.0.0.1:8765")
    proc = await asyncio.create_subprocess_exec(
        sys.executable,
        *args,
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        start_new_session=True,
    )
    captured = _Captured()
    drains = [
        asyncio.create_task(_drain(proc.stderr, captured.stderr)),
        asyncio.create_task(_drain(proc.stdout, captured.stdout)),
    ]
    pid = proc.pid
    try:
        await _wait_until_listening(proc, port, captured, label)
        await _http_roundtrip(port, captured, label)
        if pid is None:
            _fail(f"{label}: server pid was missing", captured.text())
        _assert_listeners(pid, port, captured.text(), label)
    finally:
        await _stop_process(proc)
        for task in drains:
            await task
    if pid is not None and _proc_exists(pid):
        _fail(f"{label}: pid {pid} still exists after stop", captured.text())
    if not await _wait_until_closed(port):
        _fail(f"{label}: port {port} still accepts after stop", captured.text())


def _distinct_ports() -> tuple[int, int]:
    first = _free_port()
    second = _free_port()
    while second == first:
        second = _free_port()
    return first, second


async def _launch_tcp(
    *,
    label: str,
    yaml_port: int,
    connect_port: int,
    extra_args: list[str],
    service_port: int | None,
) -> None:
    with tempfile.TemporaryDirectory(prefix="mcp-ts-tcp-") as tmp:
        root = Path(tmp)
        config_path = root / "service.yaml"
        _write_service_yaml(config_path, yaml_port)
        cache_dir = root / "cache"
        cache_dir.mkdir()
        env = _tcp_env(config_path, cache_dir, service_port)
        leaked = [key for key in env if key.startswith("MCP_TS_SERVICE")]
        if service_port is None and leaked:
            raise AssertionError(f"{label}: service environment leaked: {leaked}")
        if service_port is not None and env.get("MCP_TS_SERVICE_PORT") != str(service_port):
            raise AssertionError(f"{label}: MCP_TS_SERVICE_PORT was not the launch port")
        await _serve([*SERVER_ARGS, *extra_args], env, connect_port, label)


async def _stdio_project_shape(session: ClientSession, foo: Path, errlog: TextIO) -> None:
    result = await session.call_tool("register_project_tool", {"path": str(foo), "name": "smoke_test"})
    registered = _json_object(result, "register_project_tool", _stdio_detail(errlog))
    if registered.get("name") != "smoke_test":
        _fail(f"register name was {registered.get('name')!r}", _stdio_detail(errlog))
    languages = registered.get("languages")
    if not isinstance(languages, dict) or "python" not in languages or "go" in languages:
        _fail(f"register languages were {languages!r}", _stdio_detail(errlog))

    result = await session.call_tool("list_files", {"project": "smoke_test", "max_depth": 1})
    files = _payloads(result, "list_files", _stdio_detail(errlog))
    if "app.py" not in files or "pkg/nested.py" not in files:
        _fail(f"list_files max_depth=1 missed a nested file: {files!r}", _stdio_detail(errlog))

    result = await session.call_tool("get_symbols", {"project": "smoke_test", "file_path": "app.py"})
    symbols = _json_object(result, "get_symbols", _stdio_detail(errlog))
    if "greet" not in _names(symbols, "functions") or "App" not in _names(symbols, "classes"):
        _fail(f"get_symbols missed greet or App: {symbols!r}", _stdio_detail(errlog))

    result = await session.call_tool(
        "run_query",
        {
            "project": "smoke_test",
            "query": FUNCTION_QUERY,
            "file_path": "app.py",
            "language": "python",
            "compact": True,
            "capture_filter": "name",
        },
    )
    _require_greet_capture(_payloads(result, "run_query", _stdio_detail(errlog)), _stdio_detail(errlog))

    result = await session.call_tool(
        "run_query",
        {"project": "smoke_test", "query": "(((", "language": "python"},
    )
    bad_query = _require_error(result, "bad project query", _stdio_detail(errlog))
    if "Unexpected EOF" not in bad_query or "Language is required" in bad_query or "not found" in bad_query:
        _fail(f"bad query failed for another reason: {bad_query}", _stdio_detail(errlog))


async def _stdio_scope_and_errors(session: ClientSession, errlog: TextIO) -> None:
    row, column = _inner_return_cursor(APP_SOURCE)
    result = await session.call_tool(
        "get_enclosing_scope",
        {"project": "smoke_test", "path": "app.py", "row": row, "column": column},
    )
    scope = _json_object(result, "get_enclosing_scope", _stdio_detail(errlog))
    if scope.get("name") != "inner" or scope.get("kind") != "function":
        _fail(f"inner return was not a function scope: {scope!r}", _stdio_detail(errlog))

    result = await session.call_tool(
        "find_text",
        {"project": "smoke_test", "pattern": "secret", "file_pattern": "**/*"},
    )
    _require_secret_scope(_payloads(result, "find_text scope", _stdio_detail(errlog)), _stdio_detail(errlog))
    result = await session.call_tool(
        "find_text",
        {"project": "smoke_test", "pattern": "secret", "file_pattern": "../*/*"},
    )
    escaped = _payloads(result, "find_text parent", _stdio_detail(errlog))
    if escaped:
        _fail(f"find_text ../*/* returned a payload: {escaped!r}", _stdio_detail(errlog))

    result = await session.call_tool("get_file", {"project": "smoke_test", "path": "bad.bin"})
    error_text = _require_error(result, "get_file bad.bin", _stdio_detail(errlog))
    undecodable = (
        "\ufffd" in error_text
        or "utf-8" not in error_text
        or "decode" not in error_text
        or "File not found" in error_text
    )
    if undecodable:
        _fail(f"get_file bad.bin was not a decode error: {error_text}", _stdio_detail(errlog))

    result = await session.call_tool("get_file_metadata", {"project": "smoke_test", "path": "missing.py"})
    missing = _require_error(result, "get_file_metadata missing.py", _stdio_detail(errlog))
    if "File not found: missing.py" not in missing or "utf-8" in missing:
        _fail(f"missing.py failed for another reason: {missing}", _stdio_detail(errlog))


async def _stdio_cache_and_remove(session: ClientSession, foo: Path, errlog: TextIO) -> None:
    alpha = foo / "alpha.py"
    result = await session.call_tool("get_symbols", {"project": "smoke_test", "file_path": "alpha.py"})
    symbols = _json_object(result, "get_symbols alpha", _stdio_detail(errlog))
    if "alpha" not in _names(symbols, "functions"):
        _fail(f"expected alpha before rewrite: {symbols!r}", _stdio_detail(errlog))
    _rewrite_keeping_mtime(alpha, BETA_SOURCE)
    result = await session.call_tool("clear_cache", {"project": "smoke_test", "file_path": "alpha.py"})
    _require_ok(result, "clear_cache", _stdio_detail(errlog))
    result = await session.call_tool("get_symbols", {"project": "smoke_test", "file_path": "alpha.py"})
    found = _names(_json_object(result, "get_symbols after clear", _stdio_detail(errlog)), "functions")
    if "beta" not in found or "alpha" in found:
        _fail(f"clear_cache did not expose the rewritten symbol: {found!r}", _stdio_detail(errlog))

    result = await session.call_tool("remove_project_tool", {"name": "smoke_test"})
    _require_ok(result, "remove_project_tool", _stdio_detail(errlog))
    result = await session.call_tool("get_symbols", {"project": "smoke_test", "file_path": "app.py"})
    removed = _require_error(result, "get_symbols after remove", _stdio_detail(errlog))
    if "Project 'smoke_test' not found" not in removed:
        _fail(f"get_symbols after remove failed for another reason: {removed}", _stdio_detail(errlog))


async def _stdio_remaining(session: ClientSession, foo: Path, errlog: TextIO) -> None:
    # remove_project_tool already ran. Register again for the remaining calls.
    result = await session.call_tool("register_project_tool", {"path": str(foo), "name": "smoke_test"})
    _require_ok(result, "register after remove", _stdio_detail(errlog))

    result = await session.call_tool(
        "analyze_complexity",
        {"project": "smoke_test", "file_path": "complexity.py"},
    )
    complexity = _json_object(result, "analyze_complexity", _stdio_detail(errlog))
    if (
        complexity.get("function_count") != 2
        or complexity.get("comment_lines") != 1
        or complexity.get("cyclomatic_complexity") != 5
        or complexity.get("max_function_complexity") != 3
        or complexity.get("avg_function_complexity") != 2.0
        or complexity.get("cognitive_complexity") != 5
    ):
        _fail(f"complexity.py metrics were {complexity!r}", _stdio_detail(errlog))
    result = await session.call_tool(
        "analyze_complexity",
        {"project": "smoke_test", "file_path": "same_row.js"},
    )
    same_row = _json_object(result, "analyze_complexity same_row", _stdio_detail(errlog))
    if same_row.get("function_count") != 1:
        _fail(f"same-row function_count was {same_row.get('function_count')!r}", _stdio_detail(errlog))

    result = await session.call_tool(
        "analyze_complexity",
        {"project": "smoke_test", "file_path": "arms.java"},
    )
    arms = _json_object(result, "analyze_complexity arms", _stdio_detail(errlog))
    expected_lines = len((foo / "arms.java").read_text(encoding="utf-8").splitlines())
    if (
        arms.get("function_count") != 0
        or arms.get("class_count") != 1
        or arms.get("line_count") != expected_lines
        or arms.get("cyclomatic_complexity") != 4
        or arms.get("max_function_complexity") != 4
        or arms.get("avg_function_complexity") != 4.0
        or arms.get("cognitive_complexity") != 3
    ):
        _fail(f"arms complexity was {arms!r}", _stdio_detail(errlog))

    result = await session.call_tool("clear_cache", {"project": "no-such-project"})
    missing_project = _require_error(result, "clear_cache missing project", _stdio_detail(errlog))
    if "Project 'no-such-project' not found" not in missing_project:
        _fail(f"missing project cleared or failed otherwise: {missing_project}", _stdio_detail(errlog))

    result = await session.call_tool(
        "run_query",
        {
            "project": "smoke_test",
            "query": FUNCTION_PARTS_QUERY,
            "language": "python",
            "compact": True,
            "capture_filter": "name",
        },
    )
    _require_compact_captures(_payloads(result, "project run_query", _stdio_detail(errlog)), _stdio_detail(errlog))

    result = await session.call_tool("list_languages", {})
    languages = _json_object(result, "list_languages", _stdio_detail(errlog))
    _require_python(languages, "list_languages", _stdio_detail(errlog))

    result = await session.call_tool("get_dependencies", {"project": "smoke_test", "file_path": "deps.py"})
    _require_modules(_json_object(result, "get_dependencies", _stdio_detail(errlog)), _stdio_detail(errlog))


@pytest.mark.asyncio(loop_scope="function")
async def test_stdio_client_session() -> None:
    """One initialized session against a temp project, not this repository."""
    env = _protocol_env()
    try:
        with tempfile.TemporaryDirectory(prefix="mcp-ts-stdio-") as tmp:
            foo = _write_project(Path(tmp))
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
                    await _stdio_project_shape(session, foo, errlog)
                    await _stdio_scope_and_errors(session, errlog)
                    await _stdio_cache_and_remove(session, foo, errlog)
                    await _stdio_remaining(session, foo, errlog)
    finally:
        _remove_tree(env["MCP_TS_CACHE_DIR"])


@pytest.mark.asyncio(loop_scope="function")
async def test_tcp_client_yaml_env_and_flag() -> None:
    """Three launches, no --config: YAML port, env over YAML, then --port over YAML.

    Env wins after auto-load at config.py:277. The flag applies only when it is
    not None (server.py:341-342). None of these launches connect to port 8765.
    """
    yaml_port = _free_port()
    await _launch_tcp(
        label="yaml port",
        yaml_port=yaml_port,
        connect_port=yaml_port,
        extra_args=[],
        service_port=None,
    )
    yaml_port, env_port = _distinct_ports()
    await _launch_tcp(
        label="env port",
        yaml_port=yaml_port,
        connect_port=env_port,
        extra_args=[],
        service_port=env_port,
    )
    yaml_port, flag_port = _distinct_ports()
    await _launch_tcp(
        label="flag port",
        yaml_port=yaml_port,
        connect_port=flag_port,
        extra_args=["--port", str(flag_port)],
        service_port=None,
    )


_GREET = "def greet(name):\n    return name\n"


def _discovery_env(*, respect_gitignore: bool) -> dict[str, str]:
    """Drop inherited security overrides, then optionally turn gitignore off."""
    env = _protocol_env()
    for key in [key for key in env if key.startswith("MCP_TS_SECURITY_")]:
        del env[key]
    if not respect_gitignore:
        env["MCP_TS_SECURITY_RESPECT_GITIGNORE"] = "false"
    return env


def _write_discovery_project(parent: Path) -> tuple[Path, Path, bool]:
    """Build the discovery tree. Return the project, linkproj, and the read result.

    The other stdio project keeps root scripts (``complexity.py``, ``deps.py``,
    ``alpha.py``) that a ``*.py`` listing must not see, so this tree is separate.
    """
    project = parent / "foo"
    project.mkdir()
    (project / "app.py").write_text(_GREET + 'KEPT_TOKEN = "kept-token"\n', encoding="utf-8")
    (project / "pkg" / "sub").mkdir(parents=True)
    (project / "pkg" / "nested.py").write_text("value = 1\n", encoding="utf-8")
    (project / "pkg" / "sub" / "deep.py").write_text("value = 2\n", encoding="utf-8")
    (project / ".venv").mkdir()
    (project / ".venv" / "hidden.py").write_text(_GREET + 'EXCLUDED_TOKEN = "excluded-token"\n', encoding="utf-8")
    (project / "node_modules" / "pkg").mkdir(parents=True)
    (project / "node_modules" / "pkg" / "index.js").write_text('const token = "node-token";\n', encoding="utf-8")
    (project / ".git").mkdir()
    (project / ".git" / "only.go").write_text("package only\n", encoding="utf-8")
    (project / ".github" / "workflows").mkdir(parents=True)
    (project / ".github" / "workflows" / "ci.yml").write_text("name: visible-token\n", encoding="utf-8")
    (project / ".gitignore").write_text("ignored/\n*.log\n!notes/important.log\nbuild/\n", encoding="utf-8")
    (project / "ignored").mkdir()
    (project / "ignored" / "skip.py").write_text(_GREET + 'IGNORED_TOKEN = "ignored-token"\n', encoding="utf-8")
    (project / "build").mkdir()
    (project / "build" / "nope.py").write_text(_GREET + 'BUILD_TOKEN = "build-token"\n', encoding="utf-8")
    (project / "build" / ".gitignore").write_text("!nope.py\n", encoding="utf-8")
    (project / "notes").mkdir()
    (project / "notes" / "debug.log").write_text("debug\n", encoding="utf-8")
    (project / "notes" / "important.log").write_text("important\n", encoding="utf-8")
    (project / "notes" / ".gitignore").write_text("!debug.log\n", encoding="utf-8")
    (project / "other").mkdir()
    (project / "other" / "debug.log").write_text("other\n", encoding="utf-8")
    (project / "quiet").mkdir()
    (project / "quiet" / "keep.py").write_text("value = 3\n", encoding="utf-8")
    quiet_ignore = project / "quiet" / ".gitignore"
    quiet_ignore.write_text("keep.py\n", encoding="utf-8")
    os.chmod(quiet_ignore, 0)
    try:
        quiet_ignore.read_text(encoding="utf-8")
    except OSError:
        unreadable = True
    else:
        unreadable = False
    outside = parent / "outside"
    outside.mkdir()
    (outside / "r.py").write_text(_GREET, encoding="utf-8")
    (project / "link").symlink_to(outside, target_is_directory=True)
    (parent / "secret-sibling").write_text("secret-sibling\n", encoding="utf-8")
    linkproj = parent / "linkproj"
    linkproj.mkdir()
    (linkproj / "app.py").write_text(_GREET, encoding="utf-8")
    ignore_target = parent / "outside-ignore"
    ignore_target.write_text("app.py\n", encoding="utf-8")
    (linkproj / ".gitignore").symlink_to(ignore_target)
    return project, linkproj, unreadable


def _require_lines(files: list[str], expected: list[str], label: str, detail: str) -> None:
    if files != expected:
        _fail(f"{label} was {files!r}, not {expected!r}", detail)


def _require_membership(
    files: list[str],
    *,
    present: set[str],
    absent: set[str],
    label: str,
    detail: str,
) -> None:
    got = set(files)
    missing = sorted(present - got)
    leaked = sorted(absent & got)
    if missing or leaked:
        _fail(f"{label} missing {missing!r} leaked {leaked!r}: {files!r}", detail)


def _string_list(result: object, label: str, detail: str) -> list[str]:
    values = _payloads(result, label, detail)
    if any(not isinstance(item, str) for item in values):
        _fail(f"{label} was not a list of paths: {values!r}", detail)
    return [item for item in values if isinstance(item, str)]


def _hit_files(items: list[object], label: str, detail: str) -> set[str]:
    files: set[str] = set()
    for item in items:
        if not isinstance(item, dict) or not isinstance(item.get("file"), str):
            _fail(f"{label} row had no file: {items!r}", detail)
        files.add(item["file"])
    return files


async def _listed(
    session: ClientSession,
    project: str,
    detail: str,
    label: str,
    arguments: dict[str, object],
) -> list[str]:
    result = await session.call_tool("list_files", {"project": project, **arguments})
    return _string_list(result, label, detail)


async def _assert_discovery(session: ClientSession, linkproj: Path, unreadable: bool, errlog: TextIO) -> None:
    """Lock the default discovery rules through the client."""
    detail = _stdio_detail(errlog)
    result = await session.call_tool(
        "register_project_tool", {"path": str(linkproj.parent / "foo"), "name": "discovery"}
    )
    _require_ok(result, "register discovery", detail)
    result = await session.call_tool("register_project_tool", {"path": str(linkproj), "name": "linkproj"})
    _require_ok(result, "register linkproj", detail)

    await _exact(session, "discovery", detail, "*.py", ["app.py"], {})
    await _exact(session, "discovery", detail, "./*.py", ["app.py"], {})
    await _exact(session, "discovery", detail, "pkg/*.py", ["pkg/nested.py"], {})
    await _exact(session, "discovery", detail, "pkg/**/*.py", ["pkg/nested.py", "pkg/sub/deep.py"], {})
    await _exact(session, "discovery", detail, "pk?/*.py", ["pkg/nested.py"], {})
    await _exact(session, "discovery", detail, "[p]kg/*.py", ["pkg/nested.py"], {})
    await _exact(session, "discovery", detail, "*/sub/*.py", ["pkg/sub/deep.py"], {})
    await _exact(session, "discovery", detail, "**", [], {})
    await _exact(session, "discovery", detail, "pkg/**", [], {})
    await _exact(session, "discovery", detail, "./pkg/*.py", ["pkg/nested.py"], {})
    await _exact(session, "discovery", detail, "pkg//*.py", ["pkg/nested.py"], {})
    await _exact(session, "discovery", detail, "*.py/", [], {})
    await _exact(session, "discovery", detail, "/no-such.py", [], {})
    await _exact(session, "discovery", detail, "link/*.py", [], {})
    await _exact(session, "linkproj", detail, "*.py", ["app.py"], {})

    bad_component = await _tool_error(
        session,
        "list_files",
        {"project": "discovery", "pattern": "**foo.py"},
        "list_files **foo.py",
        detail,
    )
    if "can only be an entire path component" not in bad_component:
        _fail(f"**foo.py failed for another reason: {bad_component}", detail)
    absolute = await _tool_error(
        session,
        "list_files",
        {"project": "discovery", "pattern": "//etc/passwd"},
        "list_files //etc/passwd",
        detail,
    )
    if "Non-relative patterns are unsupported" not in absolute:
        _fail(f"//etc/passwd failed for another reason: {absolute}", detail)
    absolute_text = await _tool_error(
        session,
        "find_text",
        {"project": "discovery", "pattern": "kept-token", "file_pattern": "/etc/passwd"},
        "find_text absolute pattern",
        detail,
    )
    if "Non-relative patterns are unsupported" not in absolute_text:
        _fail(f"absolute find_text failed for another reason: {absolute_text}", detail)

    negative = await _listed(session, "discovery", detail, "max_depth -1", {"pattern": "**/*", "max_depth": -1})
    _require_lines(negative, [], "list_files max_depth=-1", detail)
    depth_one = await _listed(session, "discovery", detail, "max_depth 1", {"pattern": "**/*", "max_depth": 1})
    if "pkg/nested.py" not in depth_one or "pkg/sub/deep.py" in depth_one:
        _fail(f"list_files max_depth=1 was {depth_one!r}", detail)

    present = {"app.py", ".github/workflows/ci.yml", "notes/important.log", "notes/debug.log"}
    absent = {
        "other/debug.log",
        ".venv/hidden.py",
        "node_modules/pkg/index.js",
        ".git/only.go",
        "ignored/skip.py",
        "build/nope.py",
        "link/r.py",
    }
    if unreadable:
        present.add("quiet/keep.py")
    else:
        absent.add("quiet/keep.py")
    everything = await _listed(session, "discovery", detail, "list_files **/*", {"pattern": "**/*"})
    _require_membership(everything, present=present, absent=absent, label="list_files **/*", detail=detail)

    result = await session.call_tool(
        "find_text", {"project": "discovery", "pattern": "kept-token", "file_pattern": "**/*"}
    )
    kept = _hit_files(_payloads(result, "find_text kept", detail), "find_text kept", detail)
    if kept != {"app.py"}:
        _fail(f"find_text kept-token was {kept!r}", detail)
    for token in ("ignored-token", "build-token"):
        result = await session.call_tool(
            "find_text", {"project": "discovery", "pattern": token, "file_pattern": "**/*"}
        )
        hits = _payloads(result, f"find_text {token}", detail)
        if hits:
            _fail(f"find_text {token} hit a gitignored file: {hits!r}", detail)

    result = await session.call_tool(
        "run_query",
        {"project": "discovery", "query": FUNCTION_QUERY, "language": "python"},
    )
    queried = _hit_files(_payloads(result, "run_query greet", detail), "run_query greet", detail)
    if "app.py" not in queried or "ignored/skip.py" in queried or "build/nope.py" in queried:
        _fail(f"run_query greet was {queried!r}", detail)
    result = await session.call_tool("find_usage", {"project": "discovery", "symbol": "greet", "language": "python"})
    usages = _hit_files(_payloads(result, "find_usage greet", detail), "find_usage greet", detail)
    if "app.py" not in usages or "ignored/skip.py" in usages or "build/nope.py" in usages:
        _fail(f"find_usage greet was {usages!r}", detail)
    result = await session.call_tool(
        "find_similar_code",
        {"project": "discovery", "snippet": _GREET, "language": "python", "threshold": 0.6},
    )
    similar = _hit_files(_payloads(result, "find_similar_code", detail), "find_similar_code", detail)
    if "app.py" not in similar or "ignored/skip.py" in similar or "build/nope.py" in similar:
        _fail(f"find_similar_code was {similar!r}", detail)

    result = await session.call_tool("get_file", {"project": "discovery", "path": ".venv/hidden.py"})
    denied = _require_error(result, "get_file hidden.py", detail)
    if "excluded directory" not in denied:
        _fail(f"get_file .venv/hidden.py was not an excluded-directory error: {denied}", detail)

    result = await session.call_tool("analyze_project", {"project": "discovery", "scan_depth": 20})
    analysis = _json_object(result, "analyze_project", detail)
    key_files = analysis.get("key_files_analysis")
    if not isinstance(key_files, dict):
        _fail(f"analyze_project key_files_analysis was {key_files!r}", detail)
    rows = key_files.get("python")
    if not isinstance(rows, list):
        _fail(f"analyze_project python sample was {rows!r}", detail)
    sampled = {row.get("file") for row in rows if isinstance(row, dict)}
    expected = {"app.py", "pkg/nested.py", "pkg/sub/deep.py"}
    if unreadable:
        expected.add("quiet/keep.py")
    if sampled != expected:
        _fail(f"analyze_project python files were {sampled!r}, not {expected!r}", detail)


async def _exact(
    session: ClientSession,
    project: str,
    detail: str,
    pattern: str,
    expected: list[str],
    extra: dict[str, object],
) -> None:
    found = await _listed(session, project, detail, f"list_files {pattern}", {"pattern": pattern, **extra})
    _require_lines(found, expected, f"list_files {pattern}", detail)


async def _tool_error(session: ClientSession, name: str, arguments: dict[str, object], label: str, detail: str) -> str:
    result = await session.call_tool(name, arguments)
    return _require_error(result, label, detail)


async def _open_stdio(
    env: dict[str, str],
    project: Path,
    linkproj: Path,
    unreadable: bool,
    *,
    respect_gitignore: bool,
) -> None:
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
            if respect_gitignore:
                await _assert_discovery(session, linkproj, unreadable, errlog)
                return
            detail = _stdio_detail(errlog)
            result = await session.call_tool("register_project_tool", {"path": str(project), "name": "discovery"})
            _require_ok(result, "register discovery flag off", detail)
            listed = await _listed(session, "discovery", detail, "flag off", {"pattern": "**/*"})
            _require_membership(
                listed,
                present={"ignored/skip.py"},
                absent={".venv/hidden.py", "node_modules/pkg/index.js", ".git/only.go"},
                label="respect_gitignore false",
                detail=detail,
            )


@pytest.mark.asyncio(loop_scope="function")
async def test_stdio_discovery_respects_gitignore_and_excluded_dirs() -> None:
    """One default launch and one with gitignore off. Neither binds port 8765."""
    caches: list[str] = []
    try:
        with tempfile.TemporaryDirectory(prefix="mcp-ts-discovery-") as tmp:
            project, linkproj, unreadable = _write_discovery_project(Path(tmp))
            for respect_gitignore in (True, False):
                env = _discovery_env(respect_gitignore=respect_gitignore)
                caches.append(env["MCP_TS_CACHE_DIR"])
                await _open_stdio(env, project, linkproj, unreadable, respect_gitignore=respect_gitignore)
    finally:
        for cache_dir in caches:
            _remove_tree(cache_dir)
