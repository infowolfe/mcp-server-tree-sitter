"""Caching system for tree-sitter parse trees."""

import logging
import threading
import time
from pathlib import Path
from typing import Any

from ..utils.path import normalize_path

# Import global_context at runtime to avoid circular imports
from ..utils.tree_sitter_types import (
    Tree,
    ensure_tree,
)

logger = logging.getLogger(__name__)


class TreeCache:
    """Cache for parsed syntax trees."""

    def __init__(
        self,
        ttl_seconds: int | None = None,
        enabled: bool = True,
    ) -> None:
        """Initialize the tree cache with explicit TTL and enabled settings."""
        self.cache: dict[str, tuple[Any, bytes, float]] = {}  # (tree, source, timestamp)
        self.lock = threading.RLock()
        self.modified_trees: dict[str, bool] = {}
        self.ttl_seconds = ttl_seconds or 300
        self.enabled = enabled

    def _get_cache_key(self, file_path: Path, language: str) -> str:
        """Generate cache key from file path and language."""
        return f"{language}:{file_path!s}:{file_path.stat().st_mtime}"

    def set_enabled(self, enabled: bool) -> None:
        """Set whether caching is enabled."""
        self.enabled = enabled

    def set_ttl_seconds(self, ttl_seconds: int) -> None:
        """Set TTL for cache entries in seconds."""
        self.ttl_seconds = ttl_seconds

    def _get_ttl_seconds(self) -> int:
        """Get current TTL setting."""
        # Always get the latest from container config
        try:
            from ..di import get_container

            config = get_container().get_config()
            return config.cache.ttl_seconds
        except (ImportError, AttributeError):
            # Fallback to instance value if container unavailable
            return self.ttl_seconds

    def _is_cache_enabled(self) -> bool:
        """Check if caching is enabled."""
        # Honor both local setting and container config
        try:
            from ..di import get_container

            config = get_container().get_config()
            is_enabled = self.enabled and config.cache.enabled
            if not is_enabled:
                logger.debug(
                    f"Cache disabled: self.enabled={self.enabled}, config.cache.enabled={config.cache.enabled}"
                )
            return is_enabled
        except (ImportError, AttributeError):
            # Fallback to instance value if container unavailable
            return self.enabled

    def cache_enabled(self) -> bool:
        """Return whether this cache should store trees."""
        return self._is_cache_enabled()

    def get(self, file_path: Path, language: str) -> tuple[Tree, bytes] | None:
        """Get cached tree if available and not expired.

        Args:
            file_path: Path to the source file
            language: Language identifier

        Returns:
            Tuple of (tree, source_bytes) if cached, None otherwise
        """
        # Check if caching is enabled
        if not self._is_cache_enabled():
            return None

        try:
            cache_key = self._get_cache_key(file_path, language)
        except (FileNotFoundError, OSError):
            return None

        with self.lock:
            if cache_key in self.cache:
                tree, source, timestamp = self.cache[cache_key]

                # Check if cache entry has expired (using current config TTL)
                ttl_seconds = self._get_ttl_seconds()
                current_time = time.time()
                entry_age = current_time - timestamp
                if entry_age > ttl_seconds:
                    logger.debug(f"Cache entry expired: age={entry_age:.2f}s, ttl={ttl_seconds}s")
                    del self.cache[cache_key]
                    if cache_key in self.modified_trees:
                        del self.modified_trees[cache_key]
                    return None

                return _copy_tree(tree), source

        return None

    def put(self, file_path: Path, language: str, tree: Tree, source: bytes) -> None:
        """Cache a parsed tree.

        Args:
            file_path: Path to the source file
            language: Language identifier
            tree: Parsed tree
            source: Source bytes
        """
        # Check if caching is enabled
        is_enabled = self._is_cache_enabled()
        if not is_enabled:
            logger.debug(f"Skipping cache for {file_path}: caching is disabled")
            return

        try:
            cache_key = self._get_cache_key(file_path, language)
        except (FileNotFoundError, OSError):
            return

        with self.lock:
            # Store a copy so the caller can walk the tree it just parsed.
            self.cache[cache_key] = (_copy_tree(tree), source, time.time())
            logger.debug(f"Added entry to cache: {file_path}, size: {len(source) / 1024:.1f}KB")

            # Mark as not modified (fresh parse)
            self.modified_trees[cache_key] = False

    def mark_modified(self, file_path: Path, language: str) -> None:
        """Mark a tree as modified for tracking changes.

        Args:
            file_path: Path to the source file
            language: Language identifier
        """
        try:
            cache_key = self._get_cache_key(file_path, language)
            with self.lock:
                if cache_key in self.cache:
                    self.modified_trees[cache_key] = True
        except (FileNotFoundError, OSError):
            pass

    def is_modified(self, file_path: Path, language: str) -> bool:
        """Check if a tree has been modified since last parse.

        Args:
            file_path: Path to the source file
            language: Language identifier

        Returns:
            True if the tree has been modified, False otherwise
        """
        try:
            cache_key = self._get_cache_key(file_path, language)
            with self.lock:
                return self.modified_trees.get(cache_key, False)
        except (FileNotFoundError, OSError):
            return False

    def update_tree(self, file_path: Path, language: str, tree: Tree, source: bytes) -> None:
        """Update a cached tree after modification.

        Args:
            file_path: Path to the source file
            language: Language identifier
            tree: Updated parsed tree
            source: Updated source bytes
        """
        self.put(file_path, language, tree, source)

    def invalidate(self, file_path: Path | None = None) -> None:
        """Invalidate cache entries.

        Args:
            file_path: If provided, invalidate only entries for this file.
                      If None, invalidate the entire cache.
        """
        with self.lock:
            if file_path is None:
                # Clear entire cache
                self.cache.clear()
                self.modified_trees.clear()
            else:
                # Clear only entries for this file
                keys_to_remove = [key for key in self.cache if str(file_path) in key]
                for key in keys_to_remove:
                    del self.cache[key]
                    if key in self.modified_trees:
                        del self.modified_trees[key]

    def invalidate_project(self, root_path: Path) -> None:
        """Drop trees whose key path is the resolved root or under it.

        The path is the text between the first and last colon. Keys are
        ``{language}:{file_path}:{mtime}``, and the path may contain a colon.
        """
        root = normalize_path(root_path)

        def under(key: str) -> bool:
            first = key.find(":")
            last = key.rfind(":")
            path = Path(key[first + 1 : last])
            return path == root or path.is_relative_to(root)

        with self.lock:
            keys = [key for key in set(self.cache) | set(self.modified_trees) if under(key)]
            for key in keys:
                self.cache.pop(key, None)
                self.modified_trees.pop(key, None)


# The TreeCache is now initialized and managed by the DependencyContainer in di.py
# No global instance is needed here anymore.


# The following function is maintained for backward compatibility
def get_tree_cache() -> TreeCache:
    """Get the tree cache from the dependency container."""
    from ..di import get_container

    return get_container().tree_cache


def _copy_tree(tree: Tree) -> Tree:
    """Return a tree this cache may store or hand out.

    tree-sitter Trees are not safe for two cursors at once. ``Tree.copy`` is
    the split the library provides. The caller keeps its own tree.
    """
    return ensure_tree(tree).copy()
