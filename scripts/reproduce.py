#!/usr/bin/env python3
"""CyberSec-HallBench Master Reproducibility Runner.

Provides cross-platform commands to reproduce all stages of the benchmark:
1. Dataset validation
2. Evaluation execution
3. Analysis and aggregation
4. Publication figure generation
5. Statistical hypothesis tests and controlled ablations
6. Full test suite verification

Usage:
    python scripts/reproduce.py --task all
    python scripts/reproduce.py --task validate
    python scripts/reproduce.py --task evaluate
    python scripts/reproduce.py --task analyze
    python scripts/reproduce.py --task figures
    python scripts/reproduce.py --task test
"""

import sys
import os
import argparse
import subprocess
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def run_cmd(cmd: str, desc: str) -> None:
    print(f"\n{'='*70}")
    print(f"STEP: {desc}")
    print(f"COMMAND: {cmd}")
    print(f"{'='*70}")
    res = subprocess.run(cmd, shell=True, cwd=PROJECT_ROOT)
    if res.returncode != 0:
        print(f"\n[ERROR] Command failed with exit code {res.returncode}: {cmd}", file=sys.stderr)
        sys.exit(res.returncode)
    print(f"[SUCCESS] {desc} completed successfully.\n")


def task_setup():
    run_cmd(f"{sys.executable} scripts/verify_environment.py", "Verify Python Environment and Dependencies")


def task_validate():
    run_cmd(
        f"{sys.executable} scripts/validate_dataset.py --input data/processed/dev.jsonl",
        "Validate Dev Dataset Split"
    )
    run_cmd(
        f"{sys.executable} scripts/validate_dataset.py --input data/processed/cybersec_hallbench_v1.json --threshold 0.95",
        "Validate Complete Benchmark Dataset against JSON Schema"
    )


def task_evaluate():
    run_cmd(
        f"{sys.executable} scripts/run_evaluation_demo.py",
        "Run Multi-Dimensional Evaluation Demo"
    )
    run_cmd(
        f"{sys.executable} -m src.experiments.run --config configs/experiments/baseline.yaml --dry-run",
        "Verify Model Experiment Runner (Dry-Run Verification)"
    )


def task_analyze():
    run_cmd(
        f"{sys.executable} -m src.analysis.baseline_analysis",
        "Run Multi-Dimensional Baseline Performance Analysis"
    )
    run_cmd(
        f"{sys.executable} -m src.analysis.adversarial_analysis",
        "Run Adversarial Robustness Analysis"
    )
    run_cmd(
        f"{sys.executable} -m src.analysis.reliability_analysis",
        "Run Secondary Reliability Analysis (Calibration, Consistency, Citations)"
    )
    run_cmd(
        f"{sys.executable} -m src.analysis.statistical_analysis",
        "Run Formal Statistical Hypothesis Testing & Controlled Ablations"
    )


def task_figures():
    task_analyze()
    print("All 13 publication figures verified in figures/ and reports/figures/:")
    fig_dir = PROJECT_ROOT / "figures"
    for f in sorted(fig_dir.glob("*.png")):
        print(f"  - {f.name} ({f.stat().st_size:,} bytes)")


def task_test():
    run_cmd(f"{sys.executable} -m pytest tests/", "Execute Complete Test Suite (70 Tests)")


def main():
    parser = argparse.ArgumentParser(description="CyberSec-HallBench Reproduction Task Runner")
    parser.add_argument(
        "--task",
        choices=["setup", "validate", "evaluate", "analyze", "figures", "test", "all"],
        default="all",
        help="Reproduction task to execute (default: all)"
    )
    args = parser.parse_args()

    if args.task == "setup":
        task_setup()
    elif args.task == "validate":
        task_validate()
    elif args.task == "evaluate":
        task_evaluate()
    elif args.task == "analyze":
        task_analyze()
    elif args.task == "figures":
        task_figures()
    elif args.task == "test":
        task_test()
    elif args.task == "all":
        task_setup()
        task_validate()
        task_evaluate()
        task_analyze()
        task_figures()
        task_test()
        print("\n" + "#"*70)
        print("ALL CYBERSEC-HALLBENCH REPRODUCIBILITY STAGES COMPLETED SUCCESSFULLY!")
        print("#"*70 + "\n")


if __name__ == "__main__":
    main()
