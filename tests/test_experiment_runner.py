"""Unit tests for experiment runner pipeline, reproducibility, and CLI evaluation."""

import pytest
import json
import yaml
from pathlib import Path
from src.experiments.runner import ExperimentRunner, compute_config_hash


def test_config_hash_determinism():
    config1 = {
        "benchmark_version": "v1.0.0",
        "model": {"name": "mock-model", "provider": "mock"},
        "prompt_template": "baseline_zero_shot",
        "temperature": 0.0,
        "number_of_repetitions": 1,
        "random_seed": 42,
        "evaluator_version": "v1.0.0"
    }

    config2 = dict(config1)

    hash1 = compute_config_hash(config1)
    hash2 = compute_config_hash(config2)

    assert hash1 == hash2
    assert len(hash1) == 64  # SHA256 hex length

    # Changing temperature changes hash
    config3 = dict(config1)
    config3["temperature"] = 0.7
    assert compute_config_hash(config3) != hash1


def test_experiment_runner_dry_run(tmp_path):
    cfg = {
        "experiment_name": "test_dry_run",
        "benchmark_version": "v1.0.0",
        "model": {"name": "mock-model", "provider": "mock"},
        "prompt_template": "baseline",
        "temperature": 0.0,
        "number_of_repetitions": 1,
        "random_seed": 42,
        "evaluator_version": "v1.0.0",
        "dataset_path": str(tmp_path / "dataset.json")
    }
    cfg_file = tmp_path / "test_cfg.yaml"
    with open(cfg_file, "w", encoding="utf-8") as f:
        yaml.dump(cfg, f)

    runner = ExperimentRunner(config_path=str(cfg_file), dry_run=True)
    res = runner.run()

    assert res["dry_run"] is True
    assert "experiment_id" in res
    assert "config_hash" in res
    assert res["total_planned_requests"] > 0


def test_experiment_runner_execution_and_resumability(tmp_path, monkeypatch):
    # Set working directory context for results saving
    monkeypatch.chdir(tmp_path)

    cfg = {
        "experiment_name": "test_execution",
        "benchmark_version": "v1.0.0",
        "model": {"name": "mock-model", "provider": "mock"},
        "prompt_template": "baseline",
        "system_prompt": "You are a cyber security expert.",
        "user_prompt_template": "Q: {question}",
        "temperature": 0.0,
        "number_of_repetitions": 1,
        "random_seed": 42,
        "evaluator_version": "v1.0.0",
        "rate_limit_delay": 0.0,
        "dataset_path": str(tmp_path / "data" / "processed" / "cybersec_hallbench_v1.json")
    }
    cfg_file = tmp_path / "test_cfg.yaml"
    with open(cfg_file, "w", encoding="utf-8") as f:
        yaml.dump(cfg, f)

    # 1. First run executes requests
    runner = ExperimentRunner(config_path=str(cfg_file), dry_run=False)
    res1 = runner.run()

    assert res1["dry_run"] is False
    assert res1["executed_requests"] > 0
    assert res1["skipped_requests"] == 0

    exp_id = runner.experiment_id
    raw_log = Path("results/raw") / exp_id / "raw_responses.jsonl"
    meta_file = Path("results/raw") / exp_id / "experiment_metadata.json"

    assert raw_log.exists()
    assert meta_file.exists()

    # 2. Second run skips already completed requests
    runner2 = ExperimentRunner(config_path=str(cfg_file), dry_run=False)
    res2 = runner2.run()

    assert res2["executed_requests"] == 0
    assert res2["skipped_requests"] == res1["executed_requests"]

    # 3. Test evaluation step
    report = runner2.evaluate()
    assert "aggregate_metrics" in report
    assert report["experiment_id"] == exp_id

    proc_log = Path("results/processed") / exp_id / "processed_evaluations.jsonl"
    agg_report = Path("results/aggregated") / exp_id / "summary_report.json"

    assert proc_log.exists()
    assert agg_report.exists()
