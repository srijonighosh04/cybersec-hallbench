#!/usr/bin/env python3
"""
Dedicated deduplication script for CyberSec-HallBench datasets.

Usage:
    python scripts/deduplicate_dataset.py --input data/raw/candidate_items.jsonl --output data/interim/interim_items.jsonl
"""

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.deduplication import DeduplicationEngine

def main():
    parser = argparse.ArgumentParser(description="Deduplicate dataset items and produce transparency report.")
    parser.add_argument("--input", "-i", required=True, help="Input JSONL file")
    parser.add_argument("--output", "-o", required=True, help="Output JSONL file")
    parser.add_argument("--report", "-r", default="reports/deduplication_report", help="Base path for report (.json / .md)")
    parser.add_argument("--threshold", "-t", type=float, default=0.65, help="Near-duplicate Jaccard threshold (default: 0.65)")
    args = parser.parse_args()

    in_path = Path(args.input)
    out_path = Path(args.output)
    report_path = Path(args.report)

    if not in_path.is_file():
        print(f"Error: Input file '{in_path}' not found.", file=sys.stderr)
        sys.exit(1)

    items = []
    with open(in_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))

    print(f"Loaded {len(items)} items from {in_path}")
    engine = DeduplicationEngine(jaccard_threshold=args.threshold)
    clean_items, report = engine.process_items(items)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for item in clean_items:
            f.write(json.dumps(item) + "\n")

    engine.save_report(report, report_path)
    print(f"Deduplication complete. Saved {len(clean_items)} unique items to {out_path}")
    print(f"Report written to {report_path}.json / .md")

if __name__ == "__main__":
    main()
