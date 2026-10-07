"""Tests for configuration loading and validation."""

import pytest
from pathlib import Path
from src.utils.config import load_config, BenchmarkConfig

def test_load_default_config(default_config_path: Path):
    """Verify that default YAML config loads successfully with expected schema types."""
    config = load_config(default_config_path)
    assert isinstance(config, BenchmarkConfig)
    assert config.project.name == "CyberSec-HallBench"
    assert config.project.phase == 1
    assert config.reproducibility.seed == 42
    assert isinstance(config.evaluation.metrics, list)
    assert "factual_accuracy" in config.evaluation.metrics

def test_missing_config_raises_file_not_found():
    """Verify loading non-existent config file raises FileNotFoundError."""
    with pytest.raises(FileNotFoundError):
        load_config("configs/non_existent_config_12345.yaml")
