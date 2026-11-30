"""Discover project files without ``Path.glob``.

``Path.glob`` on 3.10 does not match ``Path.match`` or pathspec, and a
``root.glob('../*/*')`` leaves the project root. Patterns here follow the
3.12 ``Path.glob`` rules on every supported Python.
"""

import fnmatch
import logging
import os
from collections.abc import Iterator, Sequence
from pathlib import Path

from pathspec.gitignore import GitIgnoreSpec

logger = logging.getLogger(__name__)

_DIR_ONLY = frozenset({"**", ""})


def iter_files(
    root: str | Path,
    *,
    patterns: Sequence[str],
    max_depth: int | None,
    extensions: Sequence[str] | None,
    excluded_dirs: Sequence[str],
    gitignore: bool,
) -> Iterator[Path]:
    """Yield files under ``root`` that match a glob and the discovery rules.

    ``os.walk`` runs with ``followlinks=False``. Excluded directory names and,
    when ``gitignore`` is true, gitignored directories are removed from
    ``dirs`` before the walk enters them. A directory symlink is never
    followed. ``..`` matches nothing, so a pattern cannot leave ``root``.

    Args:
        root: Directory to walk.
        patterns: Glob patterns. A file is kept when any pattern matches.
        max_depth: Maximum file depth, ``len(parts) - 1``. ``None`` is unlimited.
        extensions: Suffixes without the dot, compared case-insensitively.
            ``None`` keeps every suffix.
        excluded_dirs: Directory names to prune. Exact match, not a prefix or glob.
        gitignore: When true, apply ``.gitignore`` files through ``GitIgnoreSpec``.

    Yields:
        Matching file paths. A pattern that can only match directories yields nothing.

    Raises:
        NotImplementedError: ``patterns`` contains an absolute pattern.
        ValueError: A pattern uses ``**`` inside a larger path segment.
    """
    root_path = Path(root)
    compiled = tuple(_compile_pattern(pattern) for pattern in patterns)
    excluded = set(excluded_dirs)
    suffixes = None if extensions is None else {ext.lower() for ext in extensions}
    stack: list[tuple[Path, GitIgnoreSpec]] = []

    for dirpath, dirs, files in os.walk(root_path, followlinks=False):
        current = Path(dirpath)
        relative = current.relative_to(root_path)
        depth = 0 if relative == Path(".") else len(relative.parts)
        _pop_finished(stack, current)
        if gitignore:
            spec = _read_gitignore(current)
            if spec is not None:
                stack.append((current, spec))

        kept: list[str] = []
        if max_depth is None or depth < max_depth:
            for name in dirs:
                if name in excluded:
                    continue
                child = current / name
                if _is_ignored(stack, child, is_dir=True):
                    continue
                if not any(_pattern_enters(segments, depth, name) for segments in compiled):
                    continue
                kept.append(name)
        dirs[:] = sorted(kept)

        for name in files:
            path = current / name
            if not path.is_file():
                continue
            file_relative = path.relative_to(root_path)
            if max_depth is not None and len(file_relative.parts) - 1 > max_depth:
                continue
            if suffixes is not None and path.suffix.lower()[1:] not in suffixes:
                continue
            if _is_ignored(stack, path, is_dir=False):
                continue
            if not any(_matches(file_relative.parts, segments) for segments in compiled):
                continue
            yield path


def _compile_pattern(pattern: str) -> tuple[str, ...]:
    """Return normalized glob segments.

    ``.`` and empty segments that are not trailing are dropped. A trailing
    slash stays as an empty segment and matches directories only.
    """
    if Path(pattern).is_absolute():
        raise NotImplementedError("Non-relative patterns are unsupported")
    raw = pattern.split("/")
    segments: list[str] = []
    for index, segment in enumerate(raw):
        trailing = index == len(raw) - 1
        if segment == "." or (segment == "" and not trailing):
            continue
        if "**" in segment and segment != "**":
            raise ValueError("Invalid pattern: '**' can only be an entire path component")
        segments.append(segment)
    return tuple(segments)


def _matches(parts: Sequence[str], segments: Sequence[str]) -> bool:
    """Return whether ``parts`` consumes the whole pattern as a file."""
    if not segments or segments[-1] in _DIR_ONLY:
        return False
    return _match_from(parts, 0, segments, 0)


def _match_from(parts: Sequence[str], part_index: int, segments: Sequence[str], segment_index: int) -> bool:
    """Match ``parts[part_index:]`` against ``segments[segment_index:]``."""
    if segment_index == len(segments):
        return part_index == len(parts)
    segment = segments[segment_index]
    if segment == "**":
        # A trailing ``**`` matches directories only. The caller already rejected it.
        for skip in range(len(parts) - part_index + 1):
            if _match_from(parts, part_index + skip, segments, segment_index + 1):
                return True
        return False
    if part_index >= len(parts) or not fnmatch.fnmatchcase(parts[part_index], segment):
        return False
    return _match_from(parts, part_index + 1, segments, segment_index + 1)


def _pattern_enters(segments: Sequence[str], depth: int, child: str) -> bool:
    """Return whether a pattern can match a file under ``child`` at ``depth``.

    ``depth`` indexes the normalized segments. ``**`` at or before that index
    enters every child. Any other segment enters ``child`` only when it is not
    the last segment and ``fnmatch`` accepts the name, so ``?`` and ``[`` stay
    wildcards.
    """
    for index, segment in enumerate(segments):
        if segment == "**" and index <= depth:
            return True
    if depth >= len(segments) - 1:
        return False
    return fnmatch.fnmatchcase(child, segments[depth])


def _pop_finished(stack: list[tuple[Path, GitIgnoreSpec]], current: Path) -> None:
    """Drop specs whose directory is not ``current`` and not an ancestor of it."""
    while stack:
        spec_dir = stack[-1][0]
        if current == spec_dir or _is_relative_to(current, spec_dir):
            return
        stack.pop()


def _is_relative_to(path: Path, ancestor: Path) -> bool:
    """Return whether ``path`` is strictly inside ``ancestor``."""
    try:
        path.relative_to(ancestor)
    except ValueError:
        return False
    return True


def _read_gitignore(directory: Path) -> GitIgnoreSpec | None:
    """Compile ``directory/.gitignore`` when it is a real file.

    A symlink is skipped unread. ``OSError`` and ``UnicodeDecodeError`` yield
    no rules from that file and do not fail the walk.
    """
    path = directory / ".gitignore"
    try:
        if path.is_symlink() or not path.is_file():
            return None
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        logger.debug("Skipping unreadable gitignore %s", path, exc_info=True)
        return None
    return GitIgnoreSpec.from_lines(text.splitlines())


def _is_ignored(stack: Sequence[tuple[Path, GitIgnoreSpec]], path: Path, *, is_dir: bool) -> bool:
    """Return whether the stacked specs ignore ``path``.

    Each spec sees the path relative to its own directory. A directory is
    tested with a trailing slash. A deeper spec replaces the outcome only
    when it has an opinion. ``include is True`` means ignored.
    """
    outcome: bool | None = None
    for spec_dir, spec in stack:
        if path != spec_dir and not _is_relative_to(path, spec_dir):
            continue
        relative = path.relative_to(spec_dir).as_posix()
        candidate = f"{relative}/" if is_dir else relative
        include = spec.check_file(candidate).include
        if include is not None:
            outcome = include
    return outcome is True
