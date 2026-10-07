"""Pytest configuration and shared fixtures for CyberSec-HallBench tests."""

import pytest
from pathlib import Path

@pytest.fixture
def project_root() -> Path:
    """Fixture returning absolute path to project root directory."""
    return Path(__file__).resolve().parent.parent

@pytest.fixture
def default_config_path(project_root: Path) -> Path:
    """Fixture returning path to default configuration file."""
    return project_root / "configs" / "default_config.yaml"
