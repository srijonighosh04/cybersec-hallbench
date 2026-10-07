"""Tests for project directory initialization and package imports."""

import sys
from pathlib import Path
import src

def test_package_version():
    """Verify src package imports and version string exists."""
    assert hasattr(src, "__version__")
    assert src.__version__ == "0.1.0"

def test_directory_structure_exists(project_root: Path):
    """Verify critical research repository directories exist."""
    expected_directories = [
        "configs",
        "data/raw",
        "data/interim",
        "data/processed",
        "docs",
        "src/data",
        "src/evaluation",
        "src/models",
        "src/experiments",
        "src/analysis",
        "src/utils",
        "tests",
        "notebooks",
        "experiments",
        "results",
        "figures",
        "reports/literature",
        "scripts",
    ]
    for rel_path in expected_directories:
        dir_path = project_root / rel_path
        assert dir_path.is_dir(), f"Expected directory missing: {rel_path}"
