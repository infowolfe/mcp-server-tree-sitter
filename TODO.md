# MCP Tree-sitter Server: TODO Board

## Peer-checked antipatterns (`fix/antipatterns`)

Confirmed by ts-codex, ts-claude, ts-grok, and ts-agy against current source and open issues. Left off on purpose: the blanket dead-code deletion list (public helpers, and #8/#12 want some of those symbols fixed rather than deleted), `list_installable_languages` (tests call the empty stub), and `ServerConfig` extra-ignore (Pydantic default, and the YAML tests depend on it).

### Not filed

- [x] `LanguageRegistry.is_language_available` catches `Exception` and returns `False`. Fixed: absence is `LanguageNotFoundError`; pack and installed crashes propagate, and an installed crash still falls back to the pack.
- [x] `process_node` and `process_import_node` catch `Exception`, log at debug, and skip the node. Fixed: a bad capture becomes the existing outer `ValueError` before the disk cache stores a short list.
- [x] `find_similar_code` uses `except (SecurityError, Exception)`, and `SecurityError` already subclasses `Exception` (`tools/search.py:497-499`). Fixed: skip `SecurityError` only. Do not redo the old product task below; that one is about empty results, not this catch.
- [x] `pack_version` stores `"unknown"` for the rest of the process on any error (`cache/content_cache.py:53-54`). Fixed: a lookup failure is not stored, and it is not used as a cache key.
- [x] `count_lines` returns `0` on `OSError` (`tools/file_operations.py:223-224`). Fixed: `OSError` propagates. Zero is a real line count.
- [x] Text reads use `errors="replace"` at `utils/tree_sitter_helpers.py:239`, `utils/file_io.py:19`, `:126`, `:143`, `tools/analysis.py:789`, `tools/search.py:70`, `:373`, `:486`, `tools/file_operations.py:115`, `:145`, `tools/ast_operations.py:704`, and `models/ast.py:74`. Fixed: invalid UTF-8 raises, or the result is the raw bytes or an explicit `text_error`. Parser input is still raw bytes.
- [x] `Project.scan_files` uses `{.git, node_modules, __pycache__}` only when `get_config()` raises (`models/project.py:60-61`). Fixed: the fallback is `SecurityConfig`'s default list. Partial [#3](https://github.com/infowolfe/mcp-server-tree-sitter/issues/3): that issue assumes this walk already honors `excluded_dirs`.
- [x] `parse_file` treats any `cache_enabled()` failure as cache disabled (`tools/ast_operations.py:108-110`). Fixed: only a missing method falls back to `enabled`. Any other failure propagates and is not a parse error. Partial [#7](https://github.com/infowolfe/mcp-server-tree-sitter/issues/7): unifying the parse pipelines does not name this fallback.

### Already tracked, still true

- [ ] [#7](https://github.com/infowolfe/mcp-server-tree-sitter/issues/7) item 1: `DependencyContainer()` is built at import (`di.py:62`), and `ProjectRegistry.__new__` is a process-wide singleton (`models/project.py:122`). [#13](https://github.com/infowolfe/mcp-server-tree-sitter/issues/13) is the caches calling `get_container()`, not this construction.
- [ ] [#7](https://github.com/infowolfe/mcp-server-tree-sitter/issues/7) item 2: `register_project` / `list_projects` are copied in `api.py:41` and `tools/project.py:9`, and again in `context.py` and `tools/registration.py`. The persistence tests that only reloaded `tools.project` are gone. Remaining project calls go through `api`.
- [x] [#7](https://github.com/infowolfe/mcp-server-tree-sitter/issues/7) item 3: dict / tuple / `.node` capture unpack is copied in `tools/analysis.py` and `tools/search.py`. Production callers use `iter_captures`. `query_captures` still returns the raw format, and the test copies still unpack it themselves.
- [ ] [#7](https://github.com/infowolfe/mcp-server-tree-sitter/issues/7) item 4: the `path.endswith("test.py")` branch in `get_file_content` (`tools/file_operations.py:114`) does the same slice as the normal path. Delete it and keep the test green.
- [ ] [#7](https://github.com/infowolfe/mcp-server-tree-sitter/issues/7) item 2 also covers unused `get_file_content_and_lines` (`utils/file_io.py:36`). Its only callee, `read_text_file`, goes with it.
- [ ] [#13](https://github.com/infowolfe/mcp-server-tree-sitter/issues/13) item 2: `load_from_file` logs the whole YAML and the parsed mapping at INFO (`config.py:298`, `:307`). Move that to DEBUG. `ServerConfig.from_file` already logs at DEBUG.
- [ ] [#12](https://github.com/infowolfe/mcp-server-tree-sitter/issues/12): do not redo the multi-file `query_code` option drop or the swallowed bad query. This branch already forwards `capture_filter` and `compact` (`tools/search.py:314-315`) and compiles once before the loop (`:301`, commit `5457fde`). What remains here is the per-file `(SecurityError, QueryError)` handler returning `[]` (`:317-319`). Update the issue when this branch merges so that stale part can close.

The older product board is below. It is not this review.

---

This Kanban board tracks tasks specifically focused on improving partially working commands and implementing missing features.

## In Progress

### High Priority
---

#### Fix Similar Code Detection
- **Description**: Improve the `find_similar_code` command to reliably return results
- **Tasks**:
  - [ ] Debug why command completes but doesn't return results
  - [ ] Optimize similarity threshold and matching algorithm
  - [ ] Add more detailed logging for troubleshooting
  - [ ] Create comprehensive test cases with expected results
- **Acceptance Criteria**:
  - Command reliably returns similar code snippets when they exist
  - Appropriate feedback when no similar code is found
  - Documentation updated with examples and recommended thresholds
- **Complexity**: Medium
- **Dependencies**: None

#### Complete Tree Editing and Incremental Parsing
- **Description**: Extend AST functionality to support tree manipulation
- **Tasks**:
  - [ ] Implement tree editing operations (insert, delete, replace nodes)
  - [ ] Add incremental parsing to efficiently update trees after edits
  - [ ] Ensure node IDs remain consistent during tree manipulations
- **Acceptance Criteria**:
  - Trees can be modified through API calls
  - Incremental parsing reduces parse time for small changes
  - Proper error handling for invalid modifications
- **Complexity**: High
- **Dependencies**: None

### Medium Priority
---

#### Implement UTF-16 Support
- **Description**: Add encoding detection and support for UTF-16
- **Tasks**:
  - [ ] Implement encoding detection for input files
  - [ ] Add UTF-16 to UTF-8 conversion for parser compatibility
  - [ ] Handle position mapping between different encodings
- **Acceptance Criteria**:
  - Correctly parse and handle UTF-16 encoded files
  - Maintain accurate position information in different encodings
  - Test suite includes UTF-16 encoded files
- **Complexity**: Medium
- **Dependencies**: None

#### Add Read Callable Support
- **Description**: Implement custom read strategies for efficient large file handling
- **Tasks**:
  - [ ] Create streaming parser interface for large files
  - [ ] Implement memory-efficient parsing strategy
  - [ ] Add support for custom read handlers
- **Acceptance Criteria**:
  - Successfully parse files larger than memory constraints
  - Performance tests show acceptable parsing speed
  - Documentation on how to use custom read strategies
- **Complexity**: High
- **Dependencies**: None

## Ready for Review

### High Priority
---

#### Complete MCP Context Progress Reporting
- **Description**: Implement progress reporting for long-running operations
- **Tasks**:
  - [ ] Add progress tracking to all long-running operations
  - [ ] Implement progress callbacks in the MCP context
  - [ ] Update API to report progress percentage
- **Acceptance Criteria**:
  - Long-running operations report progress
  - Progress is visible to the user
  - Cancellation is possible for operations in progress
- **Complexity**: Low
- **Dependencies**: None

## Done

*No tasks completed yet*

## Backlog

### Low Priority
---

#### Add Image Handling Support
- **Description**: Implement support for returning images/visualizations from tools
- **Tasks**:
  - [ ] Create image generation utilities for AST visualization
  - [ ] Add support for returning images in MCP responses
  - [ ] Implement SVG or PNG export of tree structures
- **Acceptance Criteria**:
  - Tools can return visual representations of code structures
  - AST visualizations can be generated and returned
- **Complexity**: Medium
- **Dependencies**: None

---

## Task Metadata

### Priority Levels
- **High**: Critical for core functionality, should be addressed immediately
- **Medium**: Important for comprehensive feature set, address after high priority items
- **Low**: Nice to have, address when resources permit

### Complexity Levels
- **Low**: Estimated 1-2 days of work
- **Medium**: Estimated 3-5 days of work
- **High**: Estimated 1-2 weeks of work
