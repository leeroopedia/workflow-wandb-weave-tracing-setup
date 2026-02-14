"""Tests for configuration loading."""

import pytest
from pathlib import Path
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.utils.config import load_config


def test_load_default_config():
    """Default config file loads without errors."""
    config = load_config()
    assert isinstance(config, dict)
    assert "project" in config
    assert "tracing" in config


def test_load_config_missing_file():
    """Loading a non-existent config raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_config("/nonexistent/path.yaml")


def test_config_has_expected_keys():
    """Default config contains all expected top-level keys."""
    config = load_config()
    expected_keys = {"project", "tracing", "publishing", "logging"}
    assert expected_keys.issubset(config.keys())


def test_config_project_name():
    """Default config has a non-empty project name."""
    config = load_config()
    project_name = config["project"]["name"]
    assert isinstance(project_name, str)
    assert len(project_name) > 0
