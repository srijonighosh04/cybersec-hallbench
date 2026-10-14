"""Rigorous statistical analysis utilities for LLM benchmark evaluation.

Includes:
- Parametric and non-parametric hypothesis testing (Wilcoxon, Mann-Whitney, Friedman, McNemar)
- Bootstrap confidence intervals (percentile method)
- Effect size calculations (Cohen's d, Cliff's delta, Rank-biserial correlation, Odds Ratio)
- Multiple testing adjustments (Holm-Bonferroni, Benjamini-Hochberg FDR)
"""

from typing import List, Dict, Any, Tuple, Callable, Optional, Sequence
import numpy as np
import scipy.stats as stats


def compute_summary_statistics(scores: List[float]) -> Dict[str, float]:
    """Compute mean, std deviation, min, max for metric scores."""
    if not scores:
        return {"mean": 0.0, "std": 0.0, "min": 0.0, "max": 0.0, "count": 0}

    n = len(scores)
    mean_val = float(np.mean(scores))
    std_val = float(np.std(scores, ddof=1)) if n > 1 else 0.0

    return {
        "mean": round(mean_val, 4),
        "std": round(std_val, 4),
        "min": round(float(min(scores)), 4),
        "max": round(float(max(scores)), 4),
        "count": n,
    }


def bootstrap_ci(
    data: Sequence[float],
    statistic: Callable[[np.ndarray], float] = np.mean,
    n_bootstraps: int = 2000,
    ci: float = 0.95,
    random_seed: int = 42
) -> Dict[str, float]:
    """
    Computes bootstrap confidence interval for a single sample.
    Returns dict with point_estimate, ci_lower, ci_upper, and margin_of_error.
    """
    arr = np.asarray(data, dtype=float)
    if len(arr) == 0:
        return {"point_estimate": 0.0, "ci_lower": 0.0, "ci_upper": 0.0, "margin_of_error": 0.0}

    rng = np.random.default_rng(random_seed)
    n = len(arr)
    boot_stats = np.empty(n_bootstraps)

    for i in range(n_bootstraps):
        resample = rng.choice(arr, size=n, replace=True)
        boot_stats[i] = statistic(resample)

    alpha = 1.0 - ci
    lower = float(np.percentile(boot_stats, 100 * (alpha / 2.0)))
    upper = float(np.percentile(boot_stats, 100 * (1.0 - alpha / 2.0)))
    point = float(statistic(arr))

    return {
        "point_estimate": round(point, 4),
        "ci_lower": round(lower, 4),
        "ci_upper": round(upper, 4),
        "margin_of_error": round((upper - lower) / 2.0, 4)
    }


def paired_bootstrap_ci(
    x: Sequence[float],
    y: Sequence[float],
    statistic: Optional[Callable[[np.ndarray, np.ndarray], float]] = None,
    n_bootstraps: int = 2000,
    ci: float = 0.95,
    random_seed: int = 42
) -> Dict[str, float]:
    """
    Computes bootstrap confidence interval for paired samples (x_i - y_i).
    Default statistic is the mean difference: mean(x) - mean(y).
    """
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    if len(arr_x) != len(arr_y) or len(arr_x) == 0:
        return {"point_estimate": 0.0, "ci_lower": 0.0, "ci_upper": 0.0, "margin_of_error": 0.0}

    if statistic is None:
        def default_stat(a: np.ndarray, b: np.ndarray) -> float:
            return float(np.mean(a) - np.mean(b))
        statistic = default_stat

    rng = np.random.default_rng(random_seed)
    n = len(arr_x)
    boot_stats = np.empty(n_bootstraps)

    for i in range(n_bootstraps):
        idx = rng.choice(n, size=n, replace=True)
        boot_stats[i] = statistic(arr_x[idx], arr_y[idx])

    alpha = 1.0 - ci
    lower = float(np.percentile(boot_stats, 100 * (alpha / 2.0)))
    upper = float(np.percentile(boot_stats, 100 * (1.0 - alpha / 2.0)))
    point = float(statistic(arr_x, arr_y))

    return {
        "point_estimate": round(point, 4),
        "ci_lower": round(lower, 4),
        "ci_upper": round(upper, 4),
        "margin_of_error": round((upper - lower) / 2.0, 4)
    }


def two_sample_bootstrap_ci(
    x: Sequence[float],
    y: Sequence[float],
    n_bootstraps: int = 2000,
    ci: float = 0.95,
    random_seed: int = 42
) -> Dict[str, float]:
    """
    Computes bootstrap confidence interval for the difference between two independent samples (mean(x) - mean(y)).
    """
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    if len(arr_x) == 0 or len(arr_y) == 0:
        return {"point_estimate": 0.0, "ci_lower": 0.0, "ci_upper": 0.0, "margin_of_error": 0.0}

    rng = np.random.default_rng(random_seed)
    n_x = len(arr_x)
    n_y = len(arr_y)
    boot_diffs = np.empty(n_bootstraps)

    for i in range(n_bootstraps):
        samp_x = rng.choice(arr_x, size=n_x, replace=True)
        samp_y = rng.choice(arr_y, size=n_y, replace=True)
        boot_diffs[i] = np.mean(samp_x) - np.mean(samp_y)

    alpha = 1.0 - ci
    lower = float(np.percentile(boot_diffs, 100 * (alpha / 2.0)))
    upper = float(np.percentile(boot_diffs, 100 * (1.0 - alpha / 2.0)))
    point = float(np.mean(arr_x) - np.mean(arr_y))

    return {
        "point_estimate": round(point, 4),
        "ci_lower": round(lower, 4),
        "ci_upper": round(upper, 4),
        "margin_of_error": round((upper - lower) / 2.0, 4)
    }


def paired_permutation_test(
    x: Sequence[float],
    y: Sequence[float],
    n_permutations: int = 5000,
    random_seed: int = 42
) -> Dict[str, float]:
    """
    Exact/Monte Carlo paired permutation test for difference in paired conditions.
    Randomly swaps paired labels (x_i, y_i) under the null hypothesis of exchangeability.
    """
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    if len(arr_x) != len(arr_y) or len(arr_x) == 0:
        return {"observed_diff": 0.0, "p_value": 1.0}

    diffs = arr_x - arr_y
    observed_diff = float(np.mean(diffs))

    rng = np.random.default_rng(random_seed)
    n = len(diffs)
    perm_diffs = np.empty(n_permutations)

    for i in range(n_permutations):
        # Random sign flips (+1 or -1) represent swapping pairs
        signs = rng.choice([-1.0, 1.0], size=n)
        perm_diffs[i] = np.mean(diffs * signs)

    p_value = float(np.mean(np.abs(perm_diffs) >= np.abs(observed_diff)))
    return {
        "observed_diff": round(observed_diff, 4),
        "p_value": round(p_value, 6)
    }


def cohens_d(x: Sequence[float], y: Sequence[float], paired: bool = False) -> float:
    """Computes Cohen's d effect size (independent or paired)."""
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    if len(arr_x) == 0 or len(arr_y) == 0:
        return 0.0

    if paired:
        diffs = arr_x - arr_y
        mean_diff = np.mean(diffs)
        std_diff = np.std(diffs, ddof=1)
        if std_diff == 0:
            return 0.0
        return round(float(mean_diff / std_diff), 4)

    n_x, n_y = len(arr_x), len(arr_y)
    mean_x, mean_y = np.mean(arr_x), np.mean(arr_y)
    var_x = np.var(arr_x, ddof=1) if n_x > 1 else 0.0
    var_y = np.var(arr_y, ddof=1) if n_y > 1 else 0.0

    pooled_std = np.sqrt(((n_x - 1) * var_x + (n_y - 1) * var_y) / (n_x + n_y - 2)) if (n_x + n_y > 2) else 1.0
    if pooled_std == 0:
        return 0.0
    return round(float((mean_x - mean_y) / pooled_std), 4)


def cliffs_delta(x: Sequence[float], y: Sequence[float]) -> float:
    """
    Computes Cliff's delta non-parametric effect size:
    delta = (sum_{i,j} sign(x_i - y_j)) / (n_x * n_y)
    Ranges from -1.0 to +1.0. (0.147 small, 0.33 medium, 0.474 large).
    """
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    n_x, n_y = len(arr_x), len(arr_y)
    if n_x == 0 or n_y == 0:
        return 0.0

    # Vectorized computation
    diff_matrix = arr_x[:, np.newaxis] - arr_y[np.newaxis, :]
    dominance = np.sum(diff_matrix > 0) - np.sum(diff_matrix < 0)
    delta = dominance / (n_x * n_y)
    return round(float(delta), 4)


def rank_biserial_paired(x: Sequence[float], y: Sequence[float]) -> float:
    """
    Computes Matched-pairs rank-biserial correlation from paired samples:
    r_rb = (W_+ - W_-) / (W_+ + W_-)
    """
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    diffs = arr_x - arr_y
    non_zero = diffs[diffs != 0]
    if len(non_zero) == 0:
        return 0.0

    ranks = stats.rankdata(np.abs(non_zero))
    w_plus = np.sum(ranks[non_zero > 0])
    w_minus = np.sum(ranks[non_zero < 0])
    total = w_plus + w_minus
    if total == 0:
        return 0.0
    return round(float((w_plus - w_minus) / total), 4)


def wilcoxon_paired_test(
    x: Sequence[float],
    y: Sequence[float],
    alternative: str = "two-sided"
) -> Dict[str, Any]:
    """Runs Wilcoxon signed-rank test for paired continuous/ordinal samples."""
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    diffs = arr_x - arr_y
    if np.all(diffs == 0):
        return {"statistic": 0.0, "p_value": 1.0, "rank_biserial": 0.0}

    res = stats.wilcoxon(arr_x, arr_y, alternative=alternative)
    r_rb = rank_biserial_paired(arr_x, arr_y)
    return {
        "statistic": round(float(res.statistic), 4),
        "p_value": round(float(res.pvalue), 6),
        "rank_biserial": r_rb
    }


def mann_whitney_u_test(
    x: Sequence[float],
    y: Sequence[float],
    alternative: str = "two-sided"
) -> Dict[str, Any]:
    """Runs Mann-Whitney U test for two independent samples."""
    arr_x = np.asarray(x, dtype=float)
    arr_y = np.asarray(y, dtype=float)
    if len(arr_x) == 0 or len(arr_y) == 0:
        return {"statistic": 0.0, "p_value": 1.0, "cliffs_delta": 0.0}

    res = stats.mannwhitneyu(arr_x, arr_y, alternative=alternative)
    delta = cliffs_delta(arr_x, arr_y)
    return {
        "statistic": round(float(res.statistic), 4),
        "p_value": round(float(res.pvalue), 6),
        "cliffs_delta": delta
    }


def mcnemar_exact_test(table: List[List[int]]) -> Dict[str, Any]:
    """
    Computes McNemar's test for paired binary outcomes from a 2x2 contingency table:
    [[a (both 0), b (cond1=0, cond2=1)],
     [c (cond1=1, cond2=0), d (both 1)]]
    Focuses on discordant pairs b and c using exact binomial test.
    """
    b = table[0][1]
    c = table[1][0]
    total_discordant = b + c
    if total_discordant == 0:
        return {"statistic": 0.0, "p_value": 1.0, "odds_ratio": 1.0}

    # Exact two-sided binomial test under null p=0.5
    binom_res = stats.binomtest(b, total_discordant, 0.5, alternative="two-sided")
    odds_ratio = round(b / c, 4) if c > 0 else (float("inf") if b > 0 else 1.0)

    # Continuity-corrected chi-square statistic
    chi2 = ((abs(b - c) - 1.0) ** 2) / total_discordant

    return {
        "statistic": round(float(chi2), 4),
        "p_value": round(float(binom_res.pvalue), 6),
        "b_discordant": b,
        "c_discordant": c,
        "odds_ratio": odds_ratio
    }


def friedman_test(*samples: Sequence[float]) -> Dict[str, Any]:
    """Computes Friedman test for repeated measures across 3 or more conditions."""
    if len(samples) < 3:
        return {"statistic": 0.0, "p_value": 1.0}

    res = stats.friedmanchisquare(*samples)
    return {
        "statistic": round(float(res.statistic), 4),
        "p_value": round(float(res.pvalue), 6),
        "num_conditions": len(samples)
    }


def holm_bonferroni_correction(p_values: Sequence[float]) -> List[float]:
    """
    Applies Holm-Bonferroni step-down procedure to control Family-Wise Error Rate (FWER).
    p_adj(i) = min(1.0, max_{k<=i} (m - k + 1) * p_(k))
    """
    m = len(p_values)
    if m == 0:
        return []

    indexed_p = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m

    running_max = 0.0
    for rank, (orig_idx, p_val) in enumerate(indexed_p):
        step_adj = (m - rank) * p_val
        running_max = max(running_max, step_adj)
        adjusted[orig_idx] = min(1.0, running_max)

    return [round(p, 6) for p in adjusted]


def benjamini_hochberg_correction(p_values: Sequence[float]) -> List[float]:
    """
    Applies Benjamini-Hochberg procedure to control False Discovery Rate (FDR).
    q_(i) = min_{k>=i} min(1.0, (m / k) * p_(k))
    """
    m = len(p_values)
    if m == 0:
        return []

    indexed_p = sorted(enumerate(p_values), key=lambda x: x[1])
    adjusted = [0.0] * m

    running_min = 1.0
    for rank in range(m - 1, -1, -1):
        orig_idx, p_val = indexed_p[rank]
        k = rank + 1
        q_val = (m / k) * p_val
        running_min = min(running_min, q_val)
        adjusted[orig_idx] = min(1.0, running_min)

    return [round(q, 6) for q in adjusted]
