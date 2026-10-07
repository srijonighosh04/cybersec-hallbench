"""Dataset loader and validator module."""

import json
from pathlib import Path
from typing import List
from .schemas import BenchmarkItem

def load_benchmark_dataset(dataset_path: Path | str) -> List[BenchmarkItem]:
    """Load benchmark dataset from a JSONL file and validate against BenchmarkItem schema."""
    path = Path(dataset_path)
    if not path.is_file():
        raise FileNotFoundError(f"Benchmark dataset not found at: {path}")
        
    items: List[BenchmarkItem] = []
    with open(path, "r", encoding="utf-8") as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                data = json.loads(line)
                items.append(BenchmarkItem(**data))
            except Exception as e:
                raise ValueError(f"Error parsing line {line_num} in {path}: {e}")
                
    return items
