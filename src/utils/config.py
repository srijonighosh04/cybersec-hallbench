"""Configuration management module for CyberSec-HallBench."""

from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml
from pydantic import BaseModel, Field

class ProjectConfig(BaseModel):
    name: str = "CyberSec-HallBench"
    version: str = "0.1.0"
    description: str = ""
    phase: int = 1

class ReproducibilityConfig(BaseModel):
    seed: int = 42
    preserve_raw_outputs: bool = True
    save_intermediate_states: bool = True

class DataConfig(BaseModel):
    raw_dir: str = "data/raw"
    interim_dir: str = "data/interim"
    processed_dir: str = "data/processed"
    taxonomy_path: str = "docs/benchmark_taxonomy_draft.md"

class EvaluationConfig(BaseModel):
    metrics: List[str] = Field(default_factory=list)
    sampling_runs: int = 5
    temperature: float = 0.0

class BenchmarkConfig(BaseModel):
    project: ProjectConfig = Field(default_factory=ProjectConfig)
    reproducibility: ReproducibilityConfig = Field(default_factory=ReproducibilityConfig)
    data: DataConfig = Field(default_factory=DataConfig)
    evaluation: EvaluationConfig = Field(default_factory=EvaluationConfig)

def load_config(config_path: Path | str) -> BenchmarkConfig:
    """Load and parse YAML configuration into a validated BenchmarkConfig object."""
    path = Path(config_path)
    if not path.is_file():
        raise FileNotFoundError(f"Configuration file not found at: {path}")
        
    with open(path, "r", encoding="utf-8") as f:
        raw_data = yaml.safe_load(f) or {}
        
    return BenchmarkConfig(**raw_data)
