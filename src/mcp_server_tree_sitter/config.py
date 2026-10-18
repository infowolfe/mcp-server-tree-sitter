"""Configuration management with explicit manager class.

Environment variables can be used to override configuration settings with the following format:
- MCP_TS_SECTION_SETTING - For section settings (e.g., MCP_TS_CACHE_MAX_SIZE_MB)
- MCP_TS_SETTING - For top-level settings (e.g., MCP_TS_LOG_LEVEL)

The precedence order for configuration is:
1. Environment variables (highest)
2. Explicit updates via update_value()
3. YAML configuration from file
4. Default values (lowest)
"""

import logging
import os
from pathlib import Path
from types import UnionType
from typing import Any, Literal, Union, get_args, get_origin

import yaml
from pydantic import BaseModel, Field

# Import logging from bootstrap package
from .bootstrap import get_logger, update_log_levels

logger = get_logger(__name__)

# Directory under the XDG config home and the XDG cache home.
APP_DIR_NAME = "tree-sitter-mcp"


class CacheConfig(BaseModel):
    """Configuration for caching behavior."""

    enabled: bool = True
    max_size_mb: int = 100
    ttl_seconds: int = 300  # Time-to-live for cached items
    # Shared result directory. None uses MCP_TS_CACHE_DIR, then the XDG cache home.
    directory: str | None = None


class SecurityConfig(BaseModel):
    """Security settings."""

    max_file_size_mb: int = 5
    excluded_dirs: list[str] = Field(
        default_factory=lambda: [".git", "node_modules", "__pycache__", ".venv", "venv", ".tox"]
    )
    allowed_extensions: list[str] | None = None  # None means all extensions allowed


class LanguageConfig(BaseModel):
    """Language-specific configuration."""

    auto_install: bool = False  # DEPRECATED: No longer used with tree-sitter-language-pack
    default_max_depth: int = 5  # Default depth for AST traversal
    preferred_languages: list[str] = Field(default_factory=list)
    # Startup-only. The registry is built once and does not reload cached languages.
    prefer_installed_grammars: bool = False


class ServiceConfig(BaseModel):
    """How this process is served.

    ``server`` is the persistent listen switch. Without it the process uses
    stdio. ``socket`` is a Unix socket path and replaces host and port.
    ``mount_path`` is the streamable HTTP route. SSE keeps the SDK listen
    paths.
    """

    server: bool = False
    transport: Literal["stdio", "sse", "streamable-http"] = "stdio"
    host: str = "127.0.0.1"
    port: int = 8765
    mount_path: str = "/mcp"
    socket: str | None = None


class ServerConfig(BaseModel):
    """Main server configuration."""

    cache: CacheConfig = Field(default_factory=CacheConfig)
    security: SecurityConfig = Field(default_factory=SecurityConfig)
    language: LanguageConfig = Field(default_factory=LanguageConfig)
    service: ServiceConfig = Field(default_factory=ServiceConfig)
    log_level: str = "INFO"
    max_results_default: int = 100

    @classmethod
    def from_file(cls, path: str) -> "ServerConfig":
        """Load configuration from YAML file."""
        logger = logging.getLogger(__name__)
        config_path = Path(path)
        if not config_path.exists():
            raise FileNotFoundError(f"Config file does not exist: {path}")

        try:
            with open(config_path) as f:
                file_content = f.read()
                logger.debug(f"YAML File content:\n{file_content}")
                config_data = yaml.safe_load(file_content)

            logger.debug(f"Loaded config data: {config_data}")

            if config_data is None:
                logger.warning(f"Config file is empty or contains only comments: {path}")
                return cls()

            # Create config from file
            config = cls(**config_data)

            # Apply environment variables on top of file config
            update_config_from_env(config)

            return config
        except Exception:
            logger.exception(f"Error loading configuration from {path}")
            raise

    @classmethod
    def from_env(cls) -> "ServerConfig":
        """Load configuration from environment variables."""
        config = cls()
        update_config_from_env(config)
        return config


def update_config_from_env(config: ServerConfig) -> None:
    """Update configuration from environment variables.

    Supports two formats:
        MCP_TS_CACHE__MAX_SIZE_MB  (double underscore = explicit section separator)
        MCP_TS_CACHE_MAX_SIZE_MB   (single underscore = greedy first-part match)

    Args:
        config: The ServerConfig object to update with environment variables
    """
    logger = logging.getLogger(__name__)
    env_prefix = "MCP_TS_"

    # Get all environment variables with our prefix
    env_vars = {k: v for k, v in os.environ.items() if k.startswith(env_prefix)}

    # Process the environment variables
    for env_name, env_value in env_vars.items():
        # Remove the prefix
        key = env_name[len(env_prefix) :]
        logger.debug(f"Processing environment variable: {env_name}, key after prefix removal: {key}")

        # Double underscore format (MCP_TS_CACHE__MAX_SIZE_MB) — unambiguous
        if "__" in key:
            dparts = key.lower().split("__", 1)
            section = dparts[0]
            setting = dparts[1]
            logger.debug(f"Double underscore format: section={section}, setting={setting}")
        else:
            # Single underscore format (MCP_TS_CACHE_MAX_SIZE_MB) — greedy first-part match
            parts = key.lower().split("_")
            if len(parts) > 1 and hasattr(config, parts[0]):
                section = parts[0]
                setting = "_".join(parts[1:])
                logger.debug(f"Single underscore format: section={section}, setting={setting}")
            else:
                section = None
                setting = key.lower()
                logger.debug(f"Top-level setting: {setting}")

        # MCP_TS_CACHE_DIR selects the shared cache directory.
        if section == "cache" and setting == "dir":
            setting = "directory"

        # Apply the setting to the configuration
        if section is None:
            # Top-level setting
            if hasattr(config, setting):
                orig_value = getattr(config, setting)
                new_value = _convert_value(env_value, orig_value, _field_annotation(config, setting))
                setattr(config, setting, new_value)
                logger.debug(f"Applied environment variable {env_name} to {setting}: {orig_value} -> {new_value}")
            else:
                logger.warning(f"Unknown top-level setting in environment variable {env_name}: {setting}")
        elif hasattr(config, section):
            # Section setting
            section_obj = getattr(config, section)
            if hasattr(section_obj, setting):
                # Convert the value to the appropriate type
                orig_value = getattr(section_obj, setting)
                new_value = _convert_value(env_value, orig_value, _field_annotation(section_obj, setting))
                setattr(section_obj, setting, new_value)
                logger.debug(
                    f"Applied environment variable {env_name} to {section}.{setting}: {orig_value} -> {new_value}"
                )
            else:
                logger.warning(f"Unknown setting {setting} in section {section} from environment variable {env_name}")


def _field_annotation(model: Any, name: str) -> Any:
    """Return the declared type of a config field."""
    field = type(model).model_fields.get(name)
    if field is None:
        return type(getattr(model, name))
    return field.annotation


def _unwrap_annotation(annotation: Any) -> Any:
    """Drop None from an optional annotation so the remaining type drives conversion."""
    origin = get_origin(annotation)
    if origin not in (Union, UnionType):
        return annotation
    args = [arg for arg in get_args(annotation) if arg is not type(None)]
    if len(args) == 1:
        return args[0]
    return annotation


def _convert_value(value_str: str, current_value: Any, annotation: Any) -> Any:
    """Convert an environment string using the field annotation, not the current value.

    Args:
        value_str: The string value from the environment variable
        current_value: The value kept when conversion fails
        annotation: The field's declared type

    Returns:
        The converted value, or the current value if conversion fails
    """
    logger = logging.getLogger(__name__)
    target = _unwrap_annotation(annotation)
    origin = get_origin(target)

    try:
        if target is bool:
            return value_str.lower() in ("true", "yes", "1", "y", "t", "on")
        if target is int:
            return int(value_str)
        if target is float:
            return float(value_str)
        if origin is list or target is list:
            return [item.strip() for item in value_str.split(",")]
        return value_str
    except (ValueError, TypeError) as e:
        logger.warning(f"Failed to convert value '{value_str}' to type {getattr(target, '__name__', target)}: {e}")
        return current_value


class ConfigurationManager:
    """Manages server configuration without relying on global variables."""

    def __init__(self, initial_config: ServerConfig | None = None) -> None:
        """Initialize with optional initial configuration.

        Auto-discovers and loads YAML config from MCP_TS_CONFIG_PATH env var
        or the default platform path (~/.config/tree-sitter-mcp/config.yaml).
        Environment variables are applied last to ensure highest precedence.
        """
        self._config = initial_config or ServerConfig()
        self._logger = logging.getLogger(__name__)

        # Auto-discover and load YAML config from env var or default path
        config_path = os.environ.get("MCP_TS_CONFIG_PATH")
        if config_path:
            path_to_load = Path(config_path)
            if not path_to_load.exists():
                raise FileNotFoundError(f"Config file does not exist: {config_path}")
            self._logger.info(f"Auto-loading configuration from {path_to_load}")
            new_config = ServerConfig.from_file(str(path_to_load))
            update_config_from_new(self._config, new_config)
        else:
            default_path = get_default_config_path()
            if default_path is not None and default_path.exists():
                self._logger.info(f"Auto-loading configuration from {default_path}")
                try:
                    new_config = ServerConfig.from_file(str(default_path))
                    update_config_from_new(self._config, new_config)
                except Exception:
                    self._logger.exception(f"Error auto-loading configuration from {default_path}")

        # Apply environment variables (highest precedence)
        update_config_from_env(self._config)

    def get_config(self) -> ServerConfig:
        """Get the current configuration."""
        return self._config

    def load_from_file(self, path: str | Path) -> ServerConfig:
        """Load configuration from a YAML file."""
        self._logger.info(f"Loading configuration from file: {path}")
        config_path = Path(path)

        # Log more information for debugging
        self._logger.info(f"Absolute path: {config_path.absolute()}")
        self._logger.info(f"Path exists: {config_path.exists()}")

        if not config_path.exists():
            raise FileNotFoundError(f"Config file does not exist: {path}")

        try:
            with open(config_path) as f:
                file_content = f.read()
                self._logger.info(f"YAML File content:\n{file_content}")
                # Check if file content is empty
                if not file_content.strip():
                    raise ValueError(f"Config file is empty: {path}")

                # Try to parse YAML
                config_data = yaml.safe_load(file_content)
                self._logger.info(f"YAML parsing successful? {config_data is not None}")

            self._logger.info(f"Loaded config data: {config_data}")

            if config_data is None:
                raise ValueError(f"Config file is empty or contains only comments: {path}")

            # Debug output before update
            self._logger.info(
                f"Before update: cache.max_size_mb = {self._config.cache.max_size_mb}, "
                f"security.max_file_size_mb = {self._config.security.max_file_size_mb}"
            )

            # Better error handling for invalid YAML data
            if not isinstance(config_data, dict):
                raise TypeError(f"YAML data is not a dictionary: {type(config_data)}")

            # Log the YAML structure
            self._logger.info(f"YAML structure: {list(config_data.keys()) if config_data else 'None'}")

            # Create new config from file data
            try:
                new_config = ServerConfig(**config_data)

                # Debug output for new config
                self._logger.info(
                    f"New config: cache.max_size_mb = {new_config.cache.max_size_mb}, "
                    f"security.max_file_size_mb = {new_config.security.max_file_size_mb}"
                )
            except Exception:
                self._logger.exception("Error creating ServerConfig from YAML data")
                raise

            # Instead of simply replacing config object, use update_config_from_new to ensure
            # all attributes are copied correctly (similar to how load_config function works)
            update_config_from_new(self._config, new_config)

            # Debug output after update
            self._logger.info(
                f"After update: cache.max_size_mb = {self._config.cache.max_size_mb}, "
                f"security.max_file_size_mb = {self._config.security.max_file_size_mb}"
            )

            # Apply environment variables AFTER loading YAML
            # This ensures environment variables have highest precedence
            self._logger.info("Applying environment variables to override YAML settings")
            update_config_from_env(self._config)

            # Log after applying environment variables to show final state
            self._logger.info(
                f"After applying env vars: cache.max_size_mb = {self._config.cache.max_size_mb}, "
                f"security.max_file_size_mb = {self._config.security.max_file_size_mb}"
            )

            # Apply configuration to dependencies
            try:
                from .di import get_container

                container = get_container()

                # Update tree cache settings
                self._logger.info(
                    f"Setting tree cache: enabled={self._config.cache.enabled}, "
                    f"size={self._config.cache.max_size_mb}MB, ttl={self._config.cache.ttl_seconds}s"
                )
                container.tree_cache.set_enabled(self._config.cache.enabled)
                container.tree_cache.set_max_size_mb(self._config.cache.max_size_mb)
                container.tree_cache.set_ttl_seconds(self._config.cache.ttl_seconds)
                container.content_cache.set_enabled(self._config.cache.enabled)

                # Update logging configuration using centralized bootstrap module
                update_log_levels(self._config.log_level)
                self._logger.debug(f"Applied log level {self._config.log_level} to mcp_server_tree_sitter loggers")

                self._logger.info("Applied configuration to dependencies")
            except (ImportError, AttributeError) as e:
                self._logger.warning(f"Could not apply config to dependencies: {e}")

            self._logger.info(f"Successfully loaded configuration from {path}")

            return self._config

        except Exception:
            self._logger.exception(f"Error loading configuration from {path}")
            raise

    def update_value(self, path: str, value: Any) -> None:
        """Update a specific configuration value by dot-notation path."""
        parts = path.split(".")

        # Store original value for logging
        old_value = None

        # Handle two levels deep for now (e.g., "cache.max_size_mb")
        if len(parts) == 2:
            section, key = parts

            if hasattr(self._config, section):
                section_obj = getattr(self._config, section)
                if hasattr(section_obj, key):
                    old_value = getattr(section_obj, key)
                    setattr(section_obj, key, value)
                    self._logger.debug(f"Updated config value {path} from {old_value} to {value}")
                else:
                    self._logger.warning(f"Unknown config key: {key} in section {section}")
            else:
                self._logger.warning(f"Unknown config section: {section}")
        # Handle top-level attributes
        elif hasattr(self._config, path):
            old_value = getattr(self._config, path)
            setattr(self._config, path, value)
            self._logger.debug(f"Updated config value {path} from {old_value} to {value}")

            # If updating log_level, apply it using centralized bootstrap function
            if path == "log_level":
                # Use centralized bootstrap module
                update_log_levels(value)
                self._logger.debug(f"Applied log level {value} to mcp_server_tree_sitter loggers")
        else:
            self._logger.warning(f"Unknown config path: {path}")

        # After direct updates, ensure environment variables still have precedence
        # by reapplying them - this ensures consistency in the precedence model
        # Environment variables > Explicit updates > YAML > Defaults
        update_config_from_env(self._config)

    def to_dict(self) -> dict[str, Any]:
        """Convert configuration to a dictionary."""
        return self._config.model_dump()


# We've removed the global CONFIG instance to eliminate global state and
# potential concurrency issues. All code should now use either:
# 1. The context's config_manager.get_config() method
# 2. A locally instantiated ServerConfig object
# 3. Configuration passed as function parameters


def get_default_config_path() -> Path | None:
    """Get the default configuration file path based on the platform."""
    import platform

    if platform.system() == "Windows":
        config_dir = Path(os.environ.get("USERPROFILE", "")) / ".config" / APP_DIR_NAME
    else:
        config_dir = Path(os.environ.get("HOME", "")) / ".config" / APP_DIR_NAME

    config_path = config_dir / "config.yaml"

    if config_path.exists():
        return config_path

    return None


def update_config_from_new(original: ServerConfig, new: ServerConfig) -> None:
    """Copy ``new`` onto ``original`` without sharing nested models or their lists."""
    for name in type(original).model_fields:
        value = getattr(new, name)
        if isinstance(value, BaseModel):
            setattr(original, name, value.model_copy(deep=True))
        else:
            setattr(original, name, value)


def load_config(config_path: str | None = None) -> ServerConfig:
    """Load and initialize configuration.

    Args:
        config_path: Path to YAML config file

    Returns:
        ServerConfig: The loaded configuration
    """
    logger = logging.getLogger(__name__)
    logger.info(f"load_config called with config_path={config_path}")

    # Create a new config instance
    config = ServerConfig()

    # Determine which config path to use
    path_to_load = None

    explicit_path = config_path is not None or bool(os.environ.get("MCP_TS_CONFIG_PATH"))
    if config_path:
        # Use explicitly provided path
        path_to_load = Path(config_path)
    elif os.environ.get("MCP_TS_CONFIG_PATH"):
        # Use path from environment variable
        config_path_env = os.environ.get("MCP_TS_CONFIG_PATH")
        if config_path_env is not None:
            path_to_load = Path(config_path_env)
    else:
        # Try to use default config path
        default_path = get_default_config_path()
        if default_path:
            path_to_load = default_path
            logger.info(f"Using default configuration from {path_to_load}")

    if path_to_load and not path_to_load.exists() and explicit_path:
        raise FileNotFoundError(f"Config file does not exist: {path_to_load}")

    # Load configuration from the determined path
    if path_to_load and path_to_load.exists():
        try:
            logger.info(f"Loading configuration from file: {path_to_load}")

            with open(path_to_load) as f:
                content = f.read()
                logger.debug(f"File content:\n{content}")
                if not content.strip():
                    logger.warning("Config file is empty")
                    # Continue to apply environment variables below
                else:
                    # Load new configuration
                    logger.info(f"Loading configuration from {path_to_load!s}")
                    new_config = ServerConfig.from_file(str(path_to_load))

                    # Debug output before update
                    logger.info(
                        f"New configuration loaded: cache.max_size_mb = {new_config.cache.max_size_mb}, "
                        f"security.max_file_size_mb = {new_config.security.max_file_size_mb}"
                    )

                    # Update the config by copying all attributes
                    update_config_from_new(config, new_config)

                    # Debug output after update
                    logger.info(f"Successfully loaded configuration from {path_to_load}")
                    logger.debug(
                        f"Updated config: cache.max_size_mb = {config.cache.max_size_mb}, "
                        f"security.max_file_size_mb = {config.security.max_file_size_mb}"
                    )

        except Exception:
            logger.exception(f"Error loading configuration from {path_to_load}")
            if explicit_path:
                raise

    # Apply environment variables to configuration
    # This ensures that environment variables have the highest precedence
    # regardless of whether a config file was found
    update_config_from_env(config)

    logger.info(
        f"Final configuration: cache.max_size_mb = {config.cache.max_size_mb}, "
        f"security.max_file_size_mb = {config.security.max_file_size_mb}"
    )

    return config
