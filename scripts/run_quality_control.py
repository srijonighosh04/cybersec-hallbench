#!/usr/bin/env python3
"""
Stand-alone Quality Control CLI script for CyberSec-HallBench.

Usage:
    python scripts/run_quality_control.py --input data/interim/interim_items.jsonl
"""

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.quality_control import QualityControlEngine

def main():
    parser = argparse.ArgumentParser(description="Run Quality Control checks on dataset items.")
    parser.add_argument("--input", "-i", required=True, help="Input JSONL file")
    parser.add_argument("--report", "-r", default="reports/quality_control_report", help="Report base path (.json / .md)")
    args = parser.parse_args()

    in_path = Path(args.input)
    if not in_path.is_file():
        print(f"Error: Input file '{in_path}' not found.", file=sys.stderr)
        sys.exit(1)

    items = []
    with open(in_path, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))

    print(f"Running Quality Control evaluation on {len(items)} records...")
    engine = QualityControlEngine()
    validated, review_queue, report = engine.process_dataset(items)

    engine.save_qc_report(report, args.report)
    print("\n=== Quality Control Summary ===")
    print(f"Total Candidate Items Evaluated: {report['total_candidate_items']}")
    print(f"Validated Items:                 {report['total_validated_items']}")
    print(f"Items Needing Review:            {report['total_requires_review_items']}")
    print(f"QC Pass Rate:                    {report['validation_pass_rate']}%")
    print(f"\nReport written to {args.report}.md / .json")

if __name__ == "__main__":
    main()
