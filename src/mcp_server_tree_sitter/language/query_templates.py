"""Query templates for common code patterns by language."""

from typing import Any

from . import installed as installed_grammars
from .templates import QUERY_TEMPLATES

_merged: set[str] = set()


def _merge_extras(language: str) -> None:
    """Add installed .scm queries without dropping built-in templates.

    Built-in templates are imported by name in ``language.templates``.
    A language argument is not a module path and is never imported.
    """
    if language in _merged:
        return
    _merged.add(language)
    current = dict(QUERY_TEMPLATES.get(language, {}))
    for name, source in installed_grammars.scm_templates_for(language).items():
        current.setdefault(name, source)
    if current:
        QUERY_TEMPLATES[language] = current


def get_query_template(language: str, template_name: str) -> str | None:
    """Get a query template for a language.

    Args:
        language: Language identifier
        template_name: Template name

    Returns:
        Query string or None if not found
    """
    _merge_extras(language)
    language_templates = QUERY_TEMPLATES.get(language)
    if language_templates:
        return language_templates.get(template_name)
    return None


def list_query_templates(language: str | list[str] | None = None) -> dict[str, Any]:
    """List available query templates.

    Args:
        language: Optional language or list of languages to filter by

    Returns:
        Dictionary of templates by language
    """
    if language:
        languages = [lang.strip() for lang in language.split(",")] if isinstance(language, str) else language
        for lang in languages:
            _merge_extras(lang)
        return {lang: QUERY_TEMPLATES.get(lang, {}) for lang in languages}
    for lang in list(QUERY_TEMPLATES):
        _merge_extras(lang)
    for lang in installed_grammars.discover_installed():
        _merge_extras(lang)
    return QUERY_TEMPLATES
