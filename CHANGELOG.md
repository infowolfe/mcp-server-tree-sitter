# Changelog

## 0.9.1

### Fixed

- Cap `tree-sitter-language-pack` below 2. 2.1.0 removed `get_parser` and the `ProcessConfig` flags this package calls, so an unlocked wheel install failed before publish.

## 0.9.0

### Added

- Config-driven daemon mode and a Click CLI.
- `analyze_complexity` counts decision nodes instead of `if`, `for`, `while`, and `try` only. The result keeps the file-level cyclomatic total and adds the per-routine max, the per-routine average, and a separate cognitive score.

### Fixed

- Discovery skips excluded and ignored directories.
- A grammar loader crash is raised instead of reported as a missing language.
- A missing or invalid config file is rejected. File and parse-cache size limits are gone.
- Cache eviction stays inside the byte limit, including when a put replaces a larger entry.
- A project cache clear drops trees and stat notes under that project only. A missing project name does not wipe every cache.
- Class methods use the class span. Import captures are not split.
- Search surfaces query failures and keeps the caller's options.
- File globs apply at every listing depth.
- A query `combine` value other than `or` is rejected.
- MCP progress calls are awaited.
- A sibling directory that shares a path prefix is rejected.
- An AST field name stays on the node path.
- Python import forms the template skipped are captured.
- A TSX function is a function scope.
- An unmapped installed grammar is found by searching files.

### Changed

- Line and structure counts come from the language pack.
- The suite is end-to-end client coverage plus critical smokes.
