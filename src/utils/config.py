"""Configuration loading utilities.

Reads YAML configuration files and merges with CLI overrides.
"""

import logging
from pathlib import Path
from typing import Any

import yaml

logger = logging.getLogger(__name__)

DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent.parent / "config" / "default.yaml"


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    """Load configuration from a YAML file.

    Args:
        config_path: Path to a YAML config file. If None, loads the
            default configuration from config/default.yaml.

    Returns:
        A dictionary of configuration values.

    Raises:
        FileNotFoundError: If the specified config file does not exist.
    """
    path = Path(config_path) if config_path else DEFAULT_CONFIG_PATH

    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")

    logger.debug("Loading config from: %s", path)
    with open(path) as f:
        config = yaml.safe_load(f)

    return config or {}
