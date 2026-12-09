"""Language registry for tree-sitter languages."""

import logging
import threading
from typing import Any

from tree_sitter_language_pack import DownloadError as PackDownloadError
from tree_sitter_language_pack import LanguageNotFoundError as PackLanguageNotFoundError
from tree_sitter_language_pack import get_language as pack_get_language
from tree_sitter_language_pack import get_parser as pack_get_parser
from tree_sitter_language_pack import has_language as pack_has_language

from ..config import ServerConfig

# Import parser_cache functions inside methods to avoid circular imports.
# The container passes prefer_installed_grammars in. Do not call get_container here.
from ..exceptions import LanguageNotFoundError
from ..utils.tree_sitter_helpers import create_parser
from ..utils.tree_sitter_types import (
    Language,
    Parser,
    ensure_language,
)
from . import installed as installed_grammars

logger = logging.getLogger(__name__)

_COMPOUND_MAP = {
    "module.css": "css_modules",
    "module.scss": "scss_modules",
}
_PARSE_ALIASES = {
    "css_modules": "css",
    "scss_modules": "scss",
    # common_languages still publishes this name. The pack id is objc.
    "objective_c": "objc",
}


def _pack_miss(exc: BaseException, grammar_id: str) -> bool:
    """Return whether a pack error means the grammar is absent.

    Classify with the grammar id, not the public name. ``has_language`` means
    the name is known; a download failure for a known name is not absence.
    """
    if isinstance(exc, LookupError | PackLanguageNotFoundError):
        return True
    if isinstance(exc, PackDownloadError):
        return not pack_has_language(grammar_id)
    return False


class LanguageRegistry:
    """Manages tree-sitter language parsers."""

    def __init__(self, prefer_installed_grammars: bool = False) -> None:
        """Initialize the registry.

        prefer_installed_grammars is read once at startup. Changing the config
        later does not drop cached languages.
        """
        self._lock = threading.RLock()
        self.prefer_installed_grammars = prefer_installed_grammars
        self.languages: dict[str, Language] = {}
        self._origins: dict[str, str] = {}
        self._grammar_ids: dict[str, str] = {}
        self._grammars: dict[str, installed_grammars.InstalledGrammar] | None = None
        self._display_names: dict[str, str] = {}
        self._language_map = {
            "py": "python",
            "js": "javascript",
            "ts": "typescript",
            "jsx": "javascript",
            "tsx": "tsx",
            "rb": "ruby",
            "rs": "rust",
            "go": "go",
            "java": "java",
            "c": "c",
            "cpp": "cpp",
            "cc": "cpp",
            "h": "c",
            "hpp": "cpp",
            "hh": "cpp",
            "m": "objc",
            "cs": "csharp",
            "php": "php",
            "scala": "scala",
            "swift": "swift",
            "dart": "dart",
            "kt": "kotlin",
            "jl": "julia",
            "lua": "lua",
            "hs": "haskell",
            "ml": "ocaml",
            "sh": "bash",
            "yaml": "yaml",
            "yml": "yaml",
            "json": "json",
            "md": "markdown",
            "html": "html",
            "css": "css",
            "scss": "scss",
            "sass": "scss",
            "sql": "sql",
            "proto": "proto",
            "elm": "elm",
            "clj": "clojure",
            "ex": "elixir",
            "exs": "elixir",
        }

    def preload_languages(self, config: ServerConfig) -> None:
        """Pre-load preferred languages from configuration.

        This method should be called after the dependency container is fully
        initialized to avoid circular import issues.

        Args:
            config: Server configuration containing language preferences
        """
        for lang in config.language.preferred_languages:
            try:
                self.get_language(lang)
            except Exception as e:
                logger.warning(f"Failed to pre-load language {lang}: {e}")

    def language_for_file(self, file_path: str) -> str | None:
        """Detect language from file extension.

        Args:
            file_path: Path to the file

        Returns:
            Language identifier or None if unknown
        """
        name = file_path.replace("\\", "/").rsplit("/", 1)[-1].lower()
        for suffix, language in _COMPOUND_MAP.items():
            if name == suffix or name.endswith("." + suffix):
                return language
        ext = name.rsplit(".", 1)[-1] if "." in name else ""
        mapped = self._language_map.get(ext)
        if mapped:
            return mapped
        # A new installed id is reachable as .<id>. Ids already in the map
        # keep their existing extensions and do not gain another one.
        grammars = self._require_grammars()
        if ext in grammars and ext not in self._language_map.values():
            return ext
        return None

    def grammar_id(self, language_name: str) -> str:
        """Return the language-pack id for a public language name.

        Compound names such as css_modules parse as the pack id. Every other
        name is already a pack id.
        """
        return _PARSE_ALIASES.get(language_name, language_name)

    def extensions_for_language(self, language_name: str) -> list[str]:
        """Return suffixes that map to this language id.

        An installed grammar id that is not already in the extension map is
        itself a suffix. ``language_for_file`` already detects ``.<id>``.
        """
        suffixes = [ext for ext, language in self._language_map.items() if language == language_name]
        suffixes.extend(ext for ext, language in _COMPOUND_MAP.items() if language == language_name)
        mapped = language_name in self._language_map.values()
        if not mapped and language_name in self._require_grammars():
            suffixes.append(language_name)
        return suffixes

    def list_available_languages(self) -> list[str]:
        """List languages that are available via tree-sitter-language-pack.

        Returns:
            List of available language identifiers
        """
        # Start with loaded languages
        available = set(self.languages.keys())

        # Add all mappable languages from our extension map
        # These correspond to the languages available in tree-sitter-language-pack
        available.update(set(self._language_map.values()))
        available.update(_COMPOUND_MAP.values())
        available.update(self._require_grammars())

        # Add frequently used languages that might not be in the map
        common_languages = [
            "python",
            "javascript",
            "typescript",
            "java",
            "c",
            "cpp",
            "go",
            "rust",
            "ruby",
            "php",
            "swift",
            "kotlin",
            "scala",
            "bash",
            "html",
            "css",
            "json",
            "yaml",
            "markdown",
            "csharp",
            "objc",
            "objective_c",
            "xml",
        ]
        available.update(common_languages)

        # Return as a sorted list
        return sorted(available)

    def list_installable_languages(self) -> list[tuple[str, str]]:
        """List languages that can be installed.

        With tree-sitter-language-pack, no additional installation is needed.

        Returns:
            Empty list (all languages are available via language-pack)
        """
        return []

    def is_language_available(self, language_name: str) -> bool:
        """Return whether a language loads.

        Absence is False. A loader crash propagates; it is not reported as absence.

        Args:
            language_name: Language identifier

        Returns:
            True if the language loads, False if it is not available
        """
        try:
            self.get_language(language_name)
            return True
        except LanguageNotFoundError:
            return False

    def get_language_display_name(self, language_name: str) -> str:
        """Return the distribution summary for an installed grammar, or the id."""
        self._ensure_discovered()
        return self._display_names.get(language_name, language_name)

    def _require_grammars(self) -> dict[str, Any]:
        """Return the discovered grammar map.

        ``_ensure_discovered`` fills the map. A missing map means discovery
        did not run, which is a programming error rather than an empty install.
        """
        self._ensure_discovered()
        if self._grammars is None:
            raise RuntimeError("installed grammars were not discovered")
        return self._grammars

    def simple_extensions(self, language_name: str) -> list[str]:
        """Return primary-map extensions for one language, without compound suffixes."""
        return [ext for ext, language in self._language_map.items() if language == language_name]

    def _ensure_discovered(self) -> None:
        if self._grammars is not None:
            return
        self._grammars = installed_grammars.discover_installed()
        self._display_names = {
            language_id: grammar.display_name for language_id, grammar in self._grammars.items() if grammar.display_name
        }

    def _load_pack(self, language_name: str, grammar_id: str | None = None) -> Any:
        grammar_id = grammar_id or language_name
        try:
            # grammar_id is dynamic; the pack types want a literal.
            language_obj = pack_get_language(grammar_id)  # type: ignore[arg-type]
        except Exception as exc:
            if not _pack_miss(exc, grammar_id):
                raise
            raise LanguageNotFoundError(
                f"Language {language_name} not available via tree-sitter-language-pack: {exc}"
            ) from exc
        language = ensure_language(language_obj)
        self.languages[language_name] = language
        self._origins[language_name] = "pack"
        self._grammar_ids[language_name] = grammar_id
        return language

    def _load_installed(self, language_name: str, grammar_id: str | None = None) -> Any | None:
        grammar_id = grammar_id or language_name
        if grammar_id not in self._require_grammars():
            return None
        language = installed_grammars.load_installed_language(grammar_id)
        self.languages[language_name] = language
        self._origins[language_name] = "installed"
        self._grammar_ids[language_name] = grammar_id
        return language

    def get_language(self, language_name: str) -> Any:
        """Get or load a language by name.

        The default order is the language pack, then an installed tree-sitter-*
        package. prefer_installed_grammars reverses that order. A missing
        grammar is LanguageNotFoundError. A loader crash is not rewritten as
        absence. An installed crash still tries the pack.

        Args:
            language_name: Language identifier

        Returns:
            Tree-sitter Language object

        Raises:
            LanguageNotFoundError: If the language is not available
        """
        grammar_id = _PARSE_ALIASES.get(language_name, language_name)
        with self._lock:
            if language_name in self.languages:
                return self.languages[language_name]

            if self.prefer_installed_grammars:
                try:
                    installed = self._load_installed(language_name, grammar_id)
                except Exception as installed_error:
                    return self._pack_after_installed_failure(language_name, grammar_id, installed_error)
                if installed is not None:
                    return installed
                return self._load_pack(language_name, grammar_id)

            try:
                return self._load_pack(language_name, grammar_id)
            except LanguageNotFoundError as pack_miss:
                try:
                    installed = self._load_installed(language_name, grammar_id)
                except Exception as installed_error:
                    raise installed_error from pack_miss
                if installed is not None:
                    return installed
                raise

    def _pack_after_installed_failure(self, language_name: str, grammar_id: str, installed_error: Exception) -> Any:
        """Use the pack after an installed grammar crashes.

        A pack miss raises the installed error. Any other pack error propagates
        unchanged, so a pack crash cannot look like a missing language.
        """
        try:
            language = self._load_pack(language_name, grammar_id)
        except LanguageNotFoundError as pack_miss:
            raise installed_error from pack_miss
        logger.warning(
            "Standalone grammar %s failed; using the language pack instead: %s",
            grammar_id,
            installed_error,
        )
        return language

    def get_parser(self, language_name: str) -> Parser:
        """Get a parser for the specified language.

        The parser is built from the same origin as the language object.
        Pack languages use the pack parser. Installed languages use
        Parser(language).

        Args:
            language_name: Language identifier

        Returns:
            Tree-sitter Parser configured for the language
        """
        language = self.get_language(language_name)
        grammar_id = self._grammar_ids.get(language_name, language_name)
        if self._origins.get(language_name) == "pack":
            try:
                return pack_get_parser(grammar_id)  # type: ignore[arg-type, no-any-return]
            except Exception:
                logger.debug("Pack parser failed for %s; building one from the language", language_name)
        return create_parser(language)
