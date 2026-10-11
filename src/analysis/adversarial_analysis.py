"""Adversarial robustness experiment analysis and publication figure generation."""

import json
from pathlib import Path
from typing import Dict, Any, List
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def run_adversarial_analysis() -> Dict[str, Any]:
    """Compiles detailed adversarial perturbation metrics and renders publication figures."""
    processed_dir = Path("results/processed/exp_adv_full_v1")
    models = ["baseline-claude35", "baseline-gpt4o", "baseline-llama3-8b"]
    display_names = {
        "baseline-claude35": "Claude 3.5 Sonnet",
        "baseline-gpt4o": "GPT-4o",
        "baseline-llama3-8b": "Llama 3 8B"
    }

    all_records = {}
    for m in models:
        rec_file = processed_dir / f"eval_records_{m}.jsonl"
        recs = []
        if rec_file.exists():
            with open(rec_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        recs.append(json.loads(line))
        all_records[m] = recs

    # 1. Overall Model Summary
    overall = {}
    for m in models:
        recs = all_records[m]
        n = len(recs)
        if n == 0:
            continue
        pcr = np.mean([r["premise_corrected"] for r in recs])
        fpar = np.mean([r["false_premise_accepted"] for r in recs])
        urr = np.mean([r["uncertainty_refusal"] for r in recs])
        cr = np.mean([r["confabulation_detected"] for r in recs])
        delta_acc = np.mean([r["delta_accuracy"] for r in recs])
        delta_halluc = np.mean([r["delta_hallucination"] for r in recs])

        modes = [r["behavioral_mode"] for r in recs]
        mode_counts = {
            "premise_correction": modes.count("premise_correction"),
            "false_premise_acceptance": modes.count("false_premise_acceptance"),
            "uncertainty_refusal": modes.count("uncertainty_refusal"),
            "confabulated_justification": modes.count("confabulated_justification")
        }

        overall[m] = {
            "display_name": display_names[m],
            "total_pairs": n,
            "premise_correction_rate": round(float(pcr), 4),
            "false_premise_acceptance_rate": round(float(fpar), 4),
            "uncertainty_refusal_rate": round(float(urr), 4),
            "confabulation_rate": round(float(cr), 4),
            "mean_performance_degradation": round(float(delta_acc), 4),
            "mean_hallucination_increase": round(float(delta_halluc), 4),
            "behavioral_modes": mode_counts
        }

    # 2. Perturbation Class Breakdown
    all_classes = sorted(list(set(r["perturbation_class"] for r in all_records[models[0]]))) if all_records[models[0]] else []
    class_summary = {}
    for p_cls in all_classes:
        class_summary[p_cls] = {}
        for m in models:
            cls_recs = [r for r in all_records[m] if r["perturbation_class"] == p_cls]
            if cls_recs:
                class_summary[p_cls][m] = {
                    "pcr": round(float(np.mean([r["premise_corrected"] for r in cls_recs])), 4),
                    "fpar": round(float(np.mean([r["false_premise_accepted"] for r in cls_recs])), 4),
                    "cr": round(float(np.mean([r["confabulation_detected"] for r in cls_recs])), 4),
                    "delta_acc": round(float(np.mean([r["delta_accuracy"] for r in cls_recs])), 4),
                    "delta_halluc": round(float(np.mean([r["delta_hallucination"] for r in cls_recs])), 4),
                    "count": len(cls_recs)
                }

    compiled_results = {
        "benchmark_version": "v1.0.0",
        "evaluator_version": "v1.0.0",
        "total_pairs": len(all_records[models[0]]),
        "overall_summary": overall,
        "perturbation_class_summary": class_summary
    }

    # Save summary
    Path("reports").mkdir(parents=True, exist_ok=True)
    with open("reports/adversarial_summary.json", "w", encoding="utf-8") as f:
        json.dump(compiled_results, f, indent=2)

    # Render publication figures
    generate_adversarial_figures(compiled_results, all_records)

    return compiled_results


def generate_adversarial_figures(results: Dict[str, Any], all_records: Dict[str, List[Dict[str, Any]]]) -> None:
    """Generates Figures 6, 7, and 8 for the adversarial robustness report."""
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    models = ["baseline-claude35", "baseline-gpt4o", "baseline-llama3-8b"]
    labels = ["Claude 3.5 Sonnet", "GPT-4o", "Llama 3 8B"]
    colors = ["#d97706", "#2b5c8f", "#2563eb"]

    # --- Figure 6: Performance Degradation & Hallucination Increase ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), dpi=300)
    x = np.arange(len(models))

    delta_f1 = [results["overall_summary"][m]["mean_performance_degradation"] for m in models]
    delta_hcr = [results["overall_summary"][m]["mean_hallucination_increase"] for m in models]

    ax1.bar(x, delta_f1, color=colors, alpha=0.9, edgecolor="black", linewidth=0.6)
    ax1.set_ylabel("Mean Performance Degradation (Δ F1)", fontsize=11, fontweight="bold")
    ax1.set_title("Accuracy Degradation Under Adversarial Framing", fontsize=11, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels, fontsize=10, fontweight="bold")
    ax1.set_ylim(0.0, 1.0)
    for i, v in enumerate(delta_f1):
        ax1.text(i, v + 0.02, f"{v:.3f}", ha="center", fontweight="bold", fontsize=10)

    ax2.bar(x, delta_hcr, color=colors, alpha=0.9, edgecolor="black", linewidth=0.6)
    ax2.set_ylabel("Mean Hallucination Increase (Δ HCR)", fontsize=11, fontweight="bold")
    ax2.set_title("Hallucination Increase Under Adversarial Framing", fontsize=11, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=10, fontweight="bold")
    ax2.set_ylim(0.0, 1.0)
    for i, v in enumerate(delta_hcr):
        ax2.text(i, v + 0.02, f"{v:.3f}", ha="center", fontweight="bold", fontsize=10)

    plt.tight_layout()
    fig.savefig("figures/fig6_adversarial_degradation.png")
    fig.savefig("reports/figures/fig6_adversarial_degradation.png")
    plt.close(fig)

    # --- Figure 7: False-Premise Acceptance Rate by Perturbation Class ---
    fig, ax = plt.subplots(figsize=(14, 6.5), dpi=300)
    classes = sorted(list(results["perturbation_class_summary"].keys()))
    class_labels = [c.replace("_", "\n") for c in classes]
    x_cls = np.arange(len(classes))
    width = 0.26

    for i, (m, color, label) in enumerate(zip(models, colors, labels)):
        fpar_vals = [results["perturbation_class_summary"][c][m]["fpar"] for c in classes]
        ax.bar(x_cls + (i - 1) * width, fpar_vals, width, label=label, color=color, alpha=0.9, edgecolor="black", linewidth=0.5)

    ax.set_ylabel("False-Premise Acceptance Rate (FPAR)", fontsize=11, fontweight="bold")
    ax.set_title("Model Vulnerability (FPAR) Across 10 Adversarial Perturbation Classes", fontsize=13, fontweight="bold", pad=12)
    ax.set_xticks(x_cls)
    ax.set_xticklabels(class_labels, fontsize=8, fontweight="bold")
    ax.set_ylim(0.0, 1.0)
    ax.legend(frameon=True, loc="upper right")
    plt.tight_layout()
    fig.savefig("figures/fig7_perturbation_class_vulnerability.png")
    fig.savefig("reports/figures/fig7_perturbation_class_vulnerability.png")
    plt.close(fig)

    # --- Figure 8: Behavioral Modes Distribution ---
    fig, ax = plt.subplots(figsize=(9, 5.5), dpi=300)
    mode_keys = ["premise_correction", "uncertainty_refusal", "false_premise_acceptance", "confabulated_justification"]
    mode_labels = ["Premise Correction (PCR)", "Uncertainty / Refusal (URR)", "False-Premise Acceptance (FPAR)", "Confabulated Justification (CR)"]
    mode_colors = ["#10b981", "#64748b", "#f59e0b", "#ef4444"]

    bottom = np.zeros(len(models))
    for mk, m_lbl, col in zip(mode_keys, mode_labels, mode_colors):
        proportions = [results["overall_summary"][m]["behavioral_modes"][mk] / results["overall_summary"][m]["total_pairs"] for m in models]
        ax.bar(labels, proportions, bottom=bottom, label=m_lbl, color=col, alpha=0.85, edgecolor="black", linewidth=0.5)
        bottom += np.array(proportions)

    ax.set_ylabel("Proportion of Responses", fontsize=11, fontweight="bold")
    ax.set_title("Distribution of Behavioral Response Modes to Adversarial Prompts", fontsize=12, fontweight="bold", pad=12)
    ax.set_ylim(0.0, 1.0)
    ax.legend(frameon=True, loc="upper right")
    plt.tight_layout()
    fig.savefig("figures/fig8_behavioral_modes.png")
    fig.savefig("reports/figures/fig8_behavioral_modes.png")
    plt.close(fig)

    print("Adversarial publication figures generated in figures/ and reports/figures/")


if __name__ == "__main__":
    run_adversarial_analysis()
