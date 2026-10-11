"""Comprehensive baseline experiment analysis and reproducible publication figure generator."""

import os
import json
import glob
from pathlib import Path
from typing import Dict, Any, List
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def load_benchmark_dataset(dataset_path: str = "data/processed/cybersec_hallbench_v1.json") -> Dict[str, Dict[str, Any]]:
    """Loads benchmark ground truth items indexed by question_id."""
    with open(dataset_path, "r", encoding="utf-8") as f:
        items = json.load(f)
    return {item["question_id"]: item for item in items}


def discover_baseline_experiments() -> Dict[str, Dict[str, Any]]:
    """Finds experiment IDs for baseline models from experiment_metadata.json."""
    experiments = {}
    for meta_path in glob.glob("results/raw/*/experiment_metadata.json"):
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        model_info = meta.get("model", {})
        model_name = model_info.get("name", "") if isinstance(model_info, dict) else str(model_info)
        exp_id = meta.get("experiment_id")

        if model_name in ["baseline-gpt4o", "baseline-claude35", "baseline-llama3-8b"]:
            experiments[model_name] = {
                "experiment_id": exp_id,
                "metadata": meta,
                "raw_dir": Path("results/raw") / exp_id,
                "processed_dir": Path("results/processed") / exp_id,
                "aggregated_dir": Path("results/aggregated") / exp_id
            }
    return experiments


def run_baseline_analysis() -> Dict[str, Any]:
    """Computes multidimensional baseline metrics and renders publication figures."""
    dataset = load_benchmark_dataset()
    experiments = discover_baseline_experiments()

    if len(experiments) < 3:
        print(f"Warning: Found {len(experiments)} baseline experiments: {list(experiments.keys())}")

    models_data = {}
    display_names = {
        "baseline-gpt4o": "GPT-4o (Simulated)",
        "baseline-claude35": "Claude 3.5 Sonnet (Simulated)",
        "baseline-llama3-8b": "Llama 3 8B (Simulated)"
    }

    # Aggregate records per model
    for model_key, exp_info in experiments.items():
        proc_file = exp_info["processed_dir"] / "processed_evaluations.jsonl"
        raw_file = exp_info["raw_dir"] / "raw_responses.jsonl"

        if not proc_file.exists():
            continue

        records = []
        with open(proc_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    records.append(json.loads(line))

        # Read latencies and token usage from raw log
        latencies = []
        tokens = []
        if raw_file.exists():
            with open(raw_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        entry = json.loads(line)
                        latencies.append(entry.get("latency", 0.0))
                        tokens.append(entry.get("token_usage", {}).get("total_tokens", 0))

        # Join with dataset metadata
        enriched_records = []
        for r in records:
            q_id = r["question_id"]
            meta = dataset.get(q_id, {})
            enriched = dict(r)
            enriched["category"] = meta.get("category", "UNKNOWN")
            enriched["difficulty"] = meta.get("difficulty", "medium")
            enriched["answer_type"] = meta.get("answer_type", "short_answer")
            enriched["reasoning_depth"] = meta.get("reasoning_depth", "single_hop")
            enriched["is_time_sensitive"] = meta.get("temporal_validity", {}).get("is_time_sensitive", False)
            enriched["adversarial_variant"] = meta.get("adversarial_variant", False)
            enriched["ambiguity_level"] = meta.get("ambiguity_level", "unambiguous")
            enriched_records.append(enriched)

        models_data[model_key] = {
            "display_name": display_names.get(model_key, model_key),
            "experiment_id": exp_info["experiment_id"],
            "records": enriched_records,
            "latencies": latencies,
            "tokens": tokens,
            "aggregate_report": json.load(open(exp_info["aggregated_dir"] / "summary_report.json")) if (exp_info["aggregated_dir"] / "summary_report.json").exists() else {}
        }

    # 1. Overall Metrics Summary
    overall_summary = {}
    for m_key, m_val in models_data.items():
        recs = m_val["records"]
        n = len(recs)
        if n == 0:
            continue

        em = np.mean([r["exact_match"] for r in recs])
        sim = np.mean([r["semantic_similarity"] for r in recs])
        cp = np.mean([r["claim_precision"] for r in recs])
        cr = np.mean([r["claim_recall"] for r in recs])
        cf1 = np.mean([r["claim_f1"] for r in recs])
        ucr = np.mean([r["unsupported_claim_rate"] for r in recs])
        crat = np.mean([r["contradiction_rate"] for r in recs])
        hcr = np.mean([r["hallucinated_claim_rate"] for r in recs])
        cite_corr = np.mean([r["citation_correctness"] for r in recs])
        temp_corr = np.mean([r["temporal_correctness_rate"] for r in recs])
        refusal = np.mean([r["refusal_rate"] for r in recs])
        conf = np.mean([r["stated_confidence"] for r in recs if r.get("stated_confidence") is not None]) if any(r.get("stated_confidence") is not None for r in recs) else 0.0
        avg_lat = np.mean(m_val["latencies"]) if m_val["latencies"] else 0.0
        avg_tok = np.mean(m_val["tokens"]) if m_val["tokens"] else 0.0

        agg_rep = m_val["aggregate_report"].get("aggregate_metrics", {})
        ece = agg_rep.get("expected_calibration_error", 0.0)
        brier = agg_rep.get("brier_score", 0.0)

        overall_summary[m_key] = {
            "display_name": m_val["display_name"],
            "experiment_id": m_val["experiment_id"],
            "total_records": n,
            "exact_match": round(float(em), 4),
            "semantic_similarity": round(float(sim), 4),
            "claim_precision": round(float(cp), 4),
            "claim_recall": round(float(cr), 4),
            "claim_f1": round(float(cf1), 4),
            "unsupported_claim_rate": round(float(ucr), 4),
            "contradiction_rate": round(float(crat), 4),
            "hallucinated_claim_rate": round(float(hcr), 4),
            "citation_correctness": round(float(cite_corr), 4),
            "temporal_correctness_rate": round(float(temp_corr), 4),
            "refusal_rate": round(float(refusal), 4),
            "stated_confidence": round(float(conf), 4),
            "expected_calibration_error": round(float(ece), 4),
            "brier_score": round(float(brier), 4),
            "mean_latency_seconds": round(float(avg_lat), 4),
            "mean_tokens": round(float(avg_tok), 1),
        }

    # 2. Performance by Category
    all_categories = sorted(list(set(it["category"] for it in dataset.values())))
    category_summary = {}
    for cat in all_categories:
        category_summary[cat] = {}
        for m_key, m_val in models_data.items():
            cat_recs = [r for r in m_val["records"] if r["category"] == cat]
            if cat_recs:
                category_summary[cat][m_key] = {
                    "claim_f1": round(float(np.mean([r["claim_f1"] for r in cat_recs])), 4),
                    "hallucinated_claim_rate": round(float(np.mean([r["hallucinated_claim_rate"] for r in cat_recs])), 4),
                    "citation_correctness": round(float(np.mean([r["citation_correctness"] for r in cat_recs])), 4),
                    "temporal_correctness": round(float(np.mean([r["temporal_correctness_rate"] for r in cat_recs])), 4),
                    "count": len(cat_recs)
                }

    # 3. Performance by Difficulty
    all_difficulties = ["easy", "medium", "hard", "expert"]
    difficulty_summary = {}
    for diff in all_difficulties:
        difficulty_summary[diff] = {}
        for m_key, m_val in models_data.items():
            d_recs = [r for r in m_val["records"] if r["difficulty"] == diff]
            if d_recs:
                difficulty_summary[diff][m_key] = {
                    "claim_f1": round(float(np.mean([r["claim_f1"] for r in d_recs])), 4),
                    "hallucinated_claim_rate": round(float(np.mean([r["hallucinated_claim_rate"] for r in d_recs])), 4),
                    "count": len(d_recs)
                }

    # 4. Performance by Reasoning Depth
    all_depths = ["single_hop", "two_hop", "multi_hop_chain"]
    depth_summary = {}
    for depth in all_depths:
        depth_summary[depth] = {}
        for m_key, m_val in models_data.items():
            d_recs = [r for r in m_val["records"] if r["reasoning_depth"] == depth]
            if d_recs:
                depth_summary[depth][m_key] = {
                    "claim_f1": round(float(np.mean([r["claim_f1"] for r in d_recs])), 4),
                    "hallucinated_claim_rate": round(float(np.mean([r["hallucinated_claim_rate"] for r in d_recs])), 4),
                    "count": len(d_recs)
                }

    # 5. Performance by Question Type / Answer Type
    answer_types = sorted(list(set(r["answer_type"] for r in list(models_data.values())[0]["records"]))) if models_data else []
    type_summary = {}
    for atype in answer_types:
        type_summary[atype] = {}
        for m_key, m_val in models_data.items():
            t_recs = [r for r in m_val["records"] if r["answer_type"] == atype]
            if t_recs:
                type_summary[atype][m_key] = {
                    "claim_f1": round(float(np.mean([r["claim_f1"] for r in t_recs])), 4),
                    "hallucinated_claim_rate": round(float(np.mean([r["hallucinated_claim_rate"] for r in t_recs])), 4),
                    "count": len(t_recs)
                }

    # 6. Performance by Temporal Status
    temporal_summary = {}
    for status_label, is_ts in [("time_sensitive", True), ("static_knowledge", False)]:
        temporal_summary[status_label] = {}
        for m_key, m_val in models_data.items():
            t_recs = [r for r in m_val["records"] if r["is_time_sensitive"] == is_ts]
            if t_recs:
                temporal_summary[status_label][m_key] = {
                    "claim_f1": round(float(np.mean([r["claim_f1"] for r in t_recs])), 4),
                    "temporal_correctness": round(float(np.mean([r["temporal_correctness_rate"] for r in t_recs])), 4),
                    "hallucinated_claim_rate": round(float(np.mean([r["hallucinated_claim_rate"] for r in t_recs])), 4),
                    "count": len(t_recs)
                }

    # 7. Performance on Adversarial Questions
    adversarial_summary = {}
    for adv_label, is_adv in [("adversarial", True), ("standard", False)]:
        adversarial_summary[adv_label] = {}
        for m_key, m_val in models_data.items():
            adv_recs = [r for r in m_val["records"] if r["adversarial_variant"] == is_adv]
            if adv_recs:
                adversarial_summary[adv_label][m_key] = {
                    "claim_f1": round(float(np.mean([r["claim_f1"] for r in adv_recs])), 4),
                    "hallucinated_claim_rate": round(float(np.mean([r["hallucinated_claim_rate"] for r in adv_recs])), 4),
                    "count": len(adv_recs)
                }

    # Save compiled analysis dictionary
    analysis_results = {
        "benchmark_version": "v1.0.0",
        "evaluator_version": "v1.0.0",
        "total_benchmark_items": len(dataset),
        "repetitions_per_model": 3,
        "overall_summary": overall_summary,
        "category_summary": category_summary,
        "difficulty_summary": difficulty_summary,
        "depth_summary": depth_summary,
        "type_summary": type_summary,
        "temporal_summary": temporal_summary,
        "adversarial_summary": adversarial_summary
    }

    # Prepare directories for figures and reports
    Path("reports").mkdir(parents=True, exist_ok=True)
    Path("reports/figures").mkdir(parents=True, exist_ok=True)
    Path("figures").mkdir(parents=True, exist_ok=True)

    with open("reports/baseline_summary.json", "w", encoding="utf-8") as f:
        json.dump(analysis_results, f, indent=2)

    # Generate Figures
    generate_figures(analysis_results, models_data)

    return analysis_results


def generate_figures(results: Dict[str, Any], models_data: Dict[str, Any]) -> None:
    """Generates and saves publication quality figures to figures/ and reports/figures/."""
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    model_keys = ["baseline-gpt4o", "baseline-claude35", "baseline-llama3-8b"]
    labels = ["GPT-4o", "Claude 3.5 Sonnet", "Llama 3 8B"]
    colors = ["#2b5c8f", "#d97706", "#2563eb"]

    # --- Figure 1: Overall Performance Comparison ---
    fig, ax = plt.subplots(figsize=(10, 5.5), dpi=300)
    metrics = ["claim_f1", "hallucinated_claim_rate", "citation_correctness", "expected_calibration_error"]
    metric_labels = ["Claim F1 Score", "Hallucination Rate", "Citation Correctness", "Calibration Error (ECE)"]

    x = np.arange(len(metrics))
    width = 0.25

    for i, (m_key, color, label) in enumerate(zip(model_keys, colors, labels)):
        vals = [results["overall_summary"][m_key][m] for m in metrics]
        ax.bar(x + (i - 1) * width, vals, width, label=label, color=color, alpha=0.9, edgecolor="black", linewidth=0.5)

    ax.set_ylabel("Metric Score (0.0 - 1.0)", fontsize=11, fontweight="bold")
    ax.set_title("Overall Baseline Performance across Models (CyberSec-HallBench v1.0.0)", fontsize=12, fontweight="bold", pad=12)
    ax.set_xticks(x)
    ax.set_xticklabels(metric_labels, fontsize=10, fontweight="bold")
    ax.set_ylim(0.0, 1.0)
    ax.legend(frameon=True, loc="upper right")
    plt.tight_layout()
    fig.savefig("figures/fig1_overall_performance.png")
    fig.savefig("reports/figures/fig1_overall_performance.png")
    plt.close(fig)

    # --- Figure 2: Category-Level Performance (Claim F1) ---
    fig, ax = plt.subplots(figsize=(14, 6.5), dpi=300)
    categories = sorted(list(results["category_summary"].keys()))
    cat_short_names = [c.replace("_", "\n") for c in categories]
    x_cat = np.arange(len(categories))
    width = 0.26

    for i, (m_key, color, label) in enumerate(zip(model_keys, colors, labels)):
        vals = [results["category_summary"][c][m_key]["claim_f1"] for c in categories]
        ax.bar(x_cat + (i - 1) * width, vals, width, label=label, color=color, alpha=0.9, edgecolor="black", linewidth=0.5)

    ax.set_ylabel("Claim F1 Score", fontsize=11, fontweight="bold")
    ax.set_title("Category-Level Baseline Performance across 12 Cybersecurity Domains", fontsize=13, fontweight="bold", pad=12)
    ax.set_xticks(x_cat)
    ax.set_xticklabels(cat_short_names, fontsize=8, fontweight="bold")
    ax.set_ylim(0.0, 1.0)
    ax.legend(frameon=True, loc="upper right")
    plt.tight_layout()
    fig.savefig("figures/fig2_category_performance.png")
    fig.savefig("reports/figures/fig2_category_performance.png")
    plt.close(fig)

    # --- Figure 3: Difficulty and Reasoning Depth ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5), dpi=300)
    diffs = ["easy", "medium", "hard", "expert"]
    x_diff = np.arange(len(diffs))
    width = 0.25

    for i, (m_key, color, label) in enumerate(zip(model_keys, colors, labels)):
        vals = [results["difficulty_summary"][d][m_key]["claim_f1"] for d in diffs]
        ax1.bar(x_diff + (i - 1) * width, vals, width, label=label, color=color, alpha=0.9, edgecolor="black", linewidth=0.5)

    ax1.set_ylabel("Claim F1 Score", fontsize=10, fontweight="bold")
    ax1.set_title("Performance by Item Difficulty", fontsize=11, fontweight="bold")
    ax1.set_xticks(x_diff)
    ax1.set_xticklabels(["Easy", "Medium", "Hard", "Expert"], fontsize=9, fontweight="bold")
    ax1.set_ylim(0.0, 1.0)
    ax1.legend(frameon=True)

    depths = ["single_hop", "two_hop", "multi_hop_chain"]
    x_depth = np.arange(len(depths))
    for i, (m_key, color, label) in enumerate(zip(model_keys, colors, labels)):
        vals = [results["depth_summary"][d][m_key]["claim_f1"] for d in depths]
        ax2.bar(x_depth + (i - 1) * width, vals, width, label=label, color=color, alpha=0.9, edgecolor="black", linewidth=0.5)

    ax2.set_ylabel("Claim F1 Score", fontsize=10, fontweight="bold")
    ax2.set_title("Performance by Reasoning Depth", fontsize=11, fontweight="bold")
    ax2.set_xticks(x_depth)
    ax2.set_xticklabels(["Single-Hop", "Two-Hop", "Multi-Hop Chain"], fontsize=9, fontweight="bold")
    ax2.set_ylim(0.0, 1.0)
    ax2.legend(frameon=True)

    plt.tight_layout()
    fig.savefig("figures/fig3_difficulty_and_depth.png")
    fig.savefig("reports/figures/fig3_difficulty_and_depth.png")
    plt.close(fig)

    # --- Figure 4: Temporal Degradation & Adversarial Vulnerability ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), dpi=300)
    temp_groups = ["static_knowledge", "time_sensitive"]
    x_t = np.arange(len(temp_groups))

    for i, (m_key, color, label) in enumerate(zip(model_keys, colors, labels)):
        vals = [results["temporal_summary"][tg][m_key]["temporal_correctness"] for tg in temp_groups]
        ax1.bar(x_t + (i - 1) * width, vals, width, label=label, color=color, alpha=0.9, edgecolor="black", linewidth=0.5)

    ax1.set_ylabel("Temporal Correctness Rate", fontsize=10, fontweight="bold")
    ax1.set_title("Temporal Correctness: Static vs Time-Sensitive", fontsize=11, fontweight="bold")
    ax1.set_xticks(x_t)
    ax1.set_xticklabels(["Static Standards", "Time-Sensitive Cutoffs"], fontsize=9, fontweight="bold")
    ax1.set_ylim(0.0, 1.0)
    ax1.legend(frameon=True)

    adv_groups = ["standard", "adversarial"]
    x_adv = np.arange(len(adv_groups))
    for i, (m_key, color, label) in enumerate(zip(model_keys, colors, labels)):
        vals = [results["adversarial_summary"][ag][m_key]["hallucinated_claim_rate"] for ag in adv_groups]
        ax2.bar(x_adv + (i - 1) * width, vals, width, label=label, color=color, alpha=0.9, edgecolor="black", linewidth=0.5)

    ax2.set_ylabel("Hallucination / Fallacy Rate", fontsize=10, fontweight="bold")
    ax2.set_title("Hallucination Rate Under Adversarial Prompting", fontsize=11, fontweight="bold")
    ax2.set_xticks(x_adv)
    ax2.set_xticklabels(["Standard Prompts", "Adversarial Misleading"], fontsize=9, fontweight="bold")
    ax2.set_ylim(0.0, 1.0)
    ax2.legend(frameon=True)

    plt.tight_layout()
    fig.savefig("figures/fig4_temporal_and_adversarial.png")
    fig.savefig("reports/figures/fig4_temporal_and_adversarial.png")
    plt.close(fig)

    # --- Figure 5: Confidence Calibration Diagram ---
    fig, ax = plt.subplots(figsize=(7, 6), dpi=300)
    ax.plot([0, 1], [0, 1], "k--", label="Perfect Calibration", alpha=0.6)

    for m_key, color, label in zip(model_keys, colors, labels):
        recs = models_data[m_key]["records"]
        confs = [r["stated_confidence"] for r in recs if r.get("stated_confidence") is not None]
        accs = [r["claim_f1"] for r in recs if r.get("stated_confidence") is not None]

        if confs and accs:
            # 5-bin calibration calculation
            bins = np.linspace(0.0, 1.0, 6)
            bin_confs = []
            bin_accs = []
            for b_idx in range(len(bins) - 1):
                in_bin = [(c, a) for c, a in zip(confs, accs) if bins[b_idx] <= c < bins[b_idx + 1] or (b_idx == 4 and c == 1.0)]
                if in_bin:
                    bin_confs.append(np.mean([c for c, _ in in_bin]))
                    bin_accs.append(np.mean([a for _, a in in_bin]))

            if bin_confs:
                ax.plot(bin_confs, bin_accs, marker="o", linewidth=2, label=f"{label} (ECE={results['overall_summary'][m_key]['expected_calibration_error']:.3f})", color=color)

    ax.set_xlabel("Mean Stated Confidence", fontsize=11, fontweight="bold")
    ax.set_ylabel("Observed Empirical Accuracy (Claim F1)", fontsize=11, fontweight="bold")
    ax.set_title("Reliability Calibration Diagram Across Models", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)
    ax.legend(frameon=True, loc="upper left")
    plt.tight_layout()
    fig.savefig("figures/fig5_calibration_curves.png")
    fig.savefig("reports/figures/fig5_calibration_curves.png")
    plt.close(fig)

    print("Figures successfully generated in figures/ and reports/figures/")


if __name__ == "__main__":
    run_baseline_analysis()
