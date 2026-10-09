#!/usr/bin/env python3
"""
Dedicated dataset split creation script for CyberSec-HallBench.

Usage:
    python scripts/create_splits.py --input data/interim/interim_items.jsonl --outdir data/processed
"""

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.splitter import DatasetSplitter

def main():
    parser = argparse.ArgumentParser(description="Partition dataset items into stratified dev, test_public, and test_private splits.")
    parser.add_argument("--input", "-i", required=True, help="Input validated JSONL file")
    parser.add_argument("--outdir", "-o", default="data/processed", help="Output directory for splits")
    parser.add_argument("--seed", "-s", type=int, default=42, help="Random seed for splitting")
    args = parser.parse_args()

    in_path = Path(args.input)
    out_dir = Path(args.outdir)

    if not in_path.is_file():
        print(f"Error: Input file '{in_path}' not found.", file=sys.stderr)
        sys.exit(1)

    items = []
    with open(in_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))

    splitter = DatasetSplitter(seed=args.seed)
    dev_items, pub_items, priv_items = splitter.split_items(items)

    out_dir.mkdir(parents=True, exist_ok=True)
    def write_file(filename: str, data: list):
        p = out_dir / filename
        with open(p, "w", encoding="utf-8") as f:
            for d in data:
                f.write(json.dumps(d) + "\n")

    write_file("dev.jsonl", dev_items)
    write_file("test_public.jsonl", pub_items)
    write_file("test_private.jsonl", priv_items)
    write_file("dataset_full.jsonl", items)

    print(f"Dataset split creation complete (seed={args.seed}):")
    print(f"  - dev.jsonl: {len(dev_items)} items")
    print(f"  - test_public.jsonl: {len(pub_items)} items")
    print(f"  - test_private.jsonl: {len(priv_items)} items")

if __name__ == "__main__":
    main()
