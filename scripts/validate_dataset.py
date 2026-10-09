#!/usr/bin/env python3
"""
Command-line validation script for CyberSec-HallBench dataset files.

Usage:
    python scripts/validate_dataset.py --input data/processed/dev.jsonl
"""

import argparse
import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.data.validator import validate_dataset_file

def main():
    parser = argparse.ArgumentParser(description="Validate CyberSec-HallBench dataset file against JSON schema and quality controls.")
    parser.add_argument("--input", "-i", required=True, help="Path to input JSON or JSONL file")
    parser.add_argument("--schema", "-s", default=None, help="Optional path to custom JSON schema file")
    parser.add_argument("--threshold", "-t", type=float, default=0.65, help="Near-duplicate Jaccard similarity threshold (default: 0.65)")
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.is_file():
        print(f"Error: Input file '{input_path}' not found.", file=sys.stderr)
        sys.exit(1)

    print(f"Validating dataset file: {input_path}")
    result = validate_dataset_file(input_path, schema_path=args.schema, similarity_threshold=args.threshold)

    print("\n=== Validation Results ===")
    print(f"Total Records Evaluated: {result['total_items']}")
    print(f"Valid Records Count:    {result['valid_items_count']}")
    
    if result["valid"]:
        print("\n[OK] Dataset validation passed successfully with zero schema errors or duplicate violations.")
        sys.exit(0)
    else:
        print(f"\n[FAIL] Validation failed with {len(result['errors'])} error(s):")
        for err in result["errors"]:
            print(f"  - {err}")
        sys.exit(1)

if __name__ == "__main__":
    main()
