#!/usr/bin/env python3
"""
Main dataset construction script for CyberSec-HallBench.

Usage:
    python scripts/build_dataset.py
"""

import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.pipeline import DatasetPipelineCoordinator

def main():
    print("=== Starting CyberSec-HallBench Dataset Construction Pipeline ===")
    coordinator = DatasetPipelineCoordinator(root_dir=PROJECT_ROOT)
    stats = coordinator.run_pipeline()
    
    print("\n=== Dataset Construction Completed Successfully ===")
    print(f"Total Validated Benchmark Items: {stats['total_validated_items']}")
    print(f"Dev Split: {stats['dev_items_count']}")
    print(f"Test Public Split: {stats['test_public_items_count']}")
    print(f"Test Private Split: {stats['test_private_items_count']}")

if __name__ == "__main__":
    main()
