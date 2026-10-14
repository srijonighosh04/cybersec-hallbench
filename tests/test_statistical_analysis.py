"""Unit and integration tests for statistical analysis utilities, hypothesis testing, and manifest validation."""

import json
from pathlib import Path
import numpy as np
import pytest

from src.analysis.stats import (
    compute_summary_statistics,
    bootstrap_ci,
    paired_bootstrap_ci,
    two_sample_bootstrap_ci,
    paired_permutation_test,
    cohens_d,
    cliffs_delta,
    rank_biserial_paired,
    wilcoxon_paired_test,
    mann_whitney_u_test,
    mcnemar_exact_test,
    friedman_test,
    holm_bonferroni_correction,
    benjamini_hochberg_correction
)


def test_compute_summary_statistics():
    data = [1.0, 2.0, 3.0, 4.0, 5.0]
    res = compute_summary_statistics(data)
    assert res["count"] == 5
    assert res["mean"] == 3.0
    assert res["min"] == 1.0
    assert res["max"] == 5.0
    assert res["std"] > 0


def test_bootstrap_ci_single_sample():
    data = [10.0, 11.0, 12.0, 13.0, 14.0]
    res = bootstrap_ci(data, n_bootstraps=500, ci=0.95, random_seed=42)
    assert res["point_estimate"] == 12.0
    assert res["ci_lower"] < res["point_estimate"] < res["ci_upper"]
    assert res["margin_of_error"] > 0


def test_paired_bootstrap_ci():
    x = [5.0, 6.0, 7.0, 8.0]
    y = [3.0, 4.0, 5.0, 6.0]
    res = paired_bootstrap_ci(x, y, n_bootstraps=500, ci=0.95, random_seed=42)
    assert res["point_estimate"] == 2.0
    assert 1.5 <= res["ci_lower"] <= 2.0
    assert 2.0 <= res["ci_upper"] <= 2.5


def test_two_sample_bootstrap_ci():
    x = [10.0, 12.0, 14.0]
    y = [4.0, 6.0, 8.0]
    res = two_sample_bootstrap_ci(x, y, n_bootstraps=500, ci=0.95, random_seed=42)
    assert res["point_estimate"] == 6.0
    assert res["ci_lower"] < 6.0 < res["ci_upper"]


def test_paired_permutation_test():
    # Clear positive shift
    x = [10.0, 11.0, 12.0, 13.0, 14.0, 15.0]
    y = [2.0, 3.0, 4.0, 5.0, 6.0, 7.0]
    res = paired_permutation_test(x, y, n_permutations=1000, random_seed=42)
    assert res["observed_diff"] == 8.0
    assert res["p_value"] < 0.05


def test_effect_sizes_cohens_d_and_cliffs_delta():
    x = [1.0, 2.0, 3.0]
    y = [4.0, 5.0, 6.0]

    d_val = cohens_d(x, y, paired=False)
    assert d_val < 0  # x is smaller than y

    delta_val = cliffs_delta(x, y)
    assert delta_val == -1.0  # complete negative dominance


def test_wilcoxon_paired_test():
    x = [10.0, 20.0, 30.0, 40.0, 50.0]
    y = [5.0, 15.0, 25.0, 35.0, 45.0]
    res = wilcoxon_paired_test(x, y, alternative="greater")
    assert res["statistic"] > 0
    assert res["p_value"] < 0.05
    assert res["rank_biserial"] == 1.0


def test_mann_whitney_u_test():
    x = [10.0, 11.0, 12.0, 13.0]
    y = [1.0, 2.0, 3.0, 4.0]
    res = mann_whitney_u_test(x, y, alternative="greater")
    assert res["statistic"] == 16.0
    assert res["p_value"] < 0.05
    assert res["cliffs_delta"] == 1.0


def test_mcnemar_exact_test():
    # Table where b=10, c=0 (discordant pairs)
    table = [[40, 10], [0, 0]]
    res = mcnemar_exact_test(table)
    assert res["b_discordant"] == 10
    assert res["c_discordant"] == 0
    assert res["p_value"] < 0.01


def test_friedman_test():
    c1 = [1.0, 2.0, 3.0, 4.0]
    c2 = [2.0, 3.0, 4.0, 5.0]
    c3 = [3.0, 4.0, 5.0, 6.0]
    res = friedman_test(c1, c2, c3)
    assert res["num_conditions"] == 3
    assert res["p_value"] < 0.05


def test_multiple_testing_corrections():
    raw_p = [0.001, 0.01, 0.04, 0.06]
    holm = holm_bonferroni_correction(raw_p)
    bh = benjamini_hochberg_correction(raw_p)

    assert len(holm) == 4
    assert len(bh) == 4
    # Monotonicity checks
    assert holm[0] <= holm[1] <= holm[2] <= holm[3]
    assert bh[0] <= bh[1] <= bh[2] <= bh[3]
    # First test should remain significant
    assert holm[0] < 0.05
    assert bh[0] < 0.05


def test_statistical_summary_and_manifest_files():
    """Verify that reports/statistical_summary.json and reports/experiment_manifest.json exist and are valid."""
    stat_file = Path("reports/statistical_summary.json")
    manifest_file = Path("reports/experiment_manifest.json")

    assert stat_file.exists(), "statistical_summary.json must exist"
    assert manifest_file.exists(), "experiment_manifest.json must exist"

    with open(stat_file, "r", encoding="utf-8") as f:
        stat_data = json.load(f)

    assert "hypothesis_testing" in stat_data
    assert "H1_direct_vs_multihop" in stat_data["hypothesis_testing"]
    assert "H3_adversarial_vulnerability" in stat_data["hypothesis_testing"]
    assert "ablation_studies" in stat_data
    assert "ablation_1_reasoning_depth" in stat_data["ablation_studies"]

    with open(manifest_file, "r", encoding="utf-8") as f:
        manifest_data = json.load(f)

    assert "benchmark_dataset" in manifest_data
    assert "experiments" in manifest_data
    assert len(manifest_data["experiments"]) >= 4
    assert "generated_figures" in manifest_data
