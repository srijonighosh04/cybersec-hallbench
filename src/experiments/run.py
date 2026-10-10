"""CLI script to execute CyberSec-HallBench model experiments.

Usage:
    python -m src.experiments.run --config configs/experiments/baseline.yaml [--dry-run] [--force] [--evaluate]
"""

import argparse
import sys
import json
from pathlib import Path
from .runner import ExperimentRunner


def main():
    parser = argparse.ArgumentParser(description="CyberSec-HallBench Model Experiment Runner")
    parser.add_argument("--config", type=str, required=True, help="Path to experiment YAML configuration file")
    parser.add_argument("--dry-run", action="store_true", help="Perform a dry-run without executing live API requests")
    parser.add_argument("--force", action="store_true", help="Force re-execution of previously completed requests")
    parser.add_argument("--evaluate", action="store_true", help="Automatically run evaluation after experiment completion")

    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.exists():
        print(f"Error: Experiment configuration file not found at '{args.config}'", file=sys.stderr)
        sys.exit(1)

    runner = ExperimentRunner(config_path=str(config_path), dry_run=args.dry_run, force=args.force)

    print(f"Starting experiment: {runner.experiment_id} (Config Hash: {runner.config_hash[:8]}...)")
    res = runner.run()

    print(json.dumps(res, indent=2))

    if args.evaluate and not args.dry_run:
        print("\nRunning evaluation on raw model responses...")
        eval_res = runner.evaluate()
        print(json.dumps(eval_res, indent=2))


if __name__ == "__main__":
    main()
