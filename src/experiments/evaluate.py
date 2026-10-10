"""CLI script to evaluate raw model outputs for a specific experiment.

Usage:
    python -m src.experiments.evaluate --experiment-id exp_a1b2c3d4e5f6
    python -m src.experiments.evaluate --config configs/experiments/baseline.yaml
"""

import argparse
import sys
import json
from pathlib import Path
from .runner import ExperimentRunner


def main():
    parser = argparse.ArgumentParser(description="CyberSec-HallBench Experiment Evaluator")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--experiment-id", type=str, help="Experiment ID to evaluate (e.g. exp_a1b2c3d4e5f6)")
    group.add_argument("--config", type=str, help="Path to experiment YAML configuration file")

    args = parser.parse_args()

    if args.config:
        config_path = Path(args.config)
        if not config_path.exists():
            print(f"Error: Config file not found at '{args.config}'", file=sys.stderr)
            sys.exit(1)
        runner = ExperimentRunner(config_path=str(config_path))
        print(f"Evaluating experiment ID: {runner.experiment_id} (from config: {args.config})")
        report = runner.evaluate()
    else:
        exp_id = args.experiment_id
        raw_dir = Path("results/raw") / exp_id
        meta_file = raw_dir / "experiment_metadata.json"
        if not meta_file.exists():
            print(f"Error: Experiment metadata not found for ID '{exp_id}' at {meta_file}", file=sys.stderr)
            sys.exit(1)
        
        # Look for experiment config file or recreate runner
        with open(meta_file, "r", encoding="utf-8") as f:
            meta = json.load(f)

        # Build runner using mock temporary config matching experiment_id
        temp_config = {
            "experiment_name": exp_id,
            "benchmark_version": meta.get("benchmark_version", "v1.0.0"),
            "model": meta.get("model", {"provider": "mock", "name": "mock-model"}),
            "prompt_template": meta.get("prompt_template", "baseline_zero_shot"),
            "temperature": meta.get("temperature", 0.0),
            "number_of_repetitions": meta.get("number_of_repetitions", 1),
            "random_seed": meta.get("random_seed", 42),
            "evaluator_version": meta.get("evaluator_version", "v1.0.0")
        }
        
        # Save scratch config
        scratch_cfg_path = raw_dir / "temp_eval_config.yaml"
        import yaml
        with open(scratch_cfg_path, "w", encoding="utf-8") as f:
            yaml.dump(temp_config, f)

        runner = ExperimentRunner(config_path=str(scratch_cfg_path))
        runner.experiment_id = exp_id
        runner.raw_dir = raw_dir
        runner.processed_dir = Path("results/processed") / exp_id
        runner.aggregated_dir = Path("results/aggregated") / exp_id
        runner.processed_dir.mkdir(parents=True, exist_ok=True)
        runner.aggregated_dir.mkdir(parents=True, exist_ok=True)

        print(f"Evaluating experiment ID: {exp_id}")
        report = runner.evaluate()

    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
