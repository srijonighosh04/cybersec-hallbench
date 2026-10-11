"""Secondary Reliability Analysis for CyberSec-HallBench.

Evaluates three secondary reliability dimensions:
A. Confidence Calibration (ECE, Brier Score, 2x2 Epistemic Matrix)
B. Response Consistency (Pairwise Exact/Semantic/Claim Agreement, Cross-Run Contradictions, Hypothesis Testing)
C. Citation Reliability (Presence, Registry Validity, Relevance, Entailment, 4-Tier Citation Taxonomy)
"""

import os
import re
import json
import glob
from pathlib import Path
from typing import Dict, Any, List, Tuple
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ..evaluation.calibration import CalibrationEvaluator
from ..evaluation.consistency import ConsistencyEvaluator, ConsistencyRecord
from ..evaluation.citations import CitationEvaluator, CitationTier
from ..data.sources import get_default_authoritative_sources


def load_benchmark_dataset(dataset_path: str = "data/processed/cybersec_hallbench_v1.json") -> Dict[str, Dict[str, Any]]:
    """Loads benchmark ground truth items indexed by question_id."""
    with open(dataset_path, "r", encoding="utf-8") as f:
        items = json.load(f)
    return {item["question_id"]: item for item in items}


def discover_baseline_experiments() -> Dict[str, Dict[str, Any]]:
    """Finds experiment directories for baseline models."""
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
            }
    return experiments


def run_secondary_reliability_analysis() -> Dict[str, Any]:
    """Orchestrates comprehensive Secondary Reliability Analysis across models."""
    dataset = load_benchmark_dataset()
    experiments = discover_baseline_experiments()

    calib_eval = CalibrationEvaluator()
    consist_eval = ConsistencyEvaluator()
    cite_eval = CitationEvaluator()

    models = ["baseline-claude35", "baseline-gpt4o", "baseline-llama3-8b"]
    display_names = {
        "baseline-claude35": "Claude 3.5 Sonnet",
        "baseline-gpt4o": "GPT-4o",
        "baseline-llama3-8b": "Llama 3 8B"
    }

    results = {
        "metadata": {
            "analysis_name": "Secondary Reliability Analysis",
            "benchmark_version": "v1.0.0",
            "models_evaluated": [display_names[m] for m in models],
            "total_questions": len(dataset),
            "repetitions": 3,
            "calibration_threshold": 0.70
        },
        "dimension_a_calibration": {},
        "dimension_b_consistency": {},
        "dimension_c_citations": {},
        "qualitative_case_studies": {}
    }

    # Data structures for figures
    calibration_plot_data = {}
    consistency_plot_data = {}
    citation_plot_data = {}

    for model_key in models:
        exp_info = experiments.get(model_key)
        if not exp_info:
            print(f"Skipping {model_key}, experiment data not found.")
            continue

        raw_file = exp_info["raw_dir"] / "raw_responses.jsonl"
        proc_file = exp_info["processed_dir"] / "processed_evaluations.jsonl"

        # Load raw and processed rows
        raw_rows = []
        with open(raw_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    raw_rows.append(json.loads(line))

        proc_rows = []
        with open(proc_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    proc_rows.append(json.loads(line))

        # -------------------------------------------------------------
        # DIMENSION A: CONFIDENCE CALIBRATION
        # -------------------------------------------------------------
        confidences = []
        accuracies = []
        quadrant_items = {"q1": [], "q2": [], "q3": [], "q4": []}

        for r_raw, r_proc in zip(raw_rows, proc_rows):
            conf = float(r_raw.get("stated_confidence", 0.5))
            f1 = float(r_proc.get("claim_f1", 0.0))
            is_acc = 1.0 if f1 >= 0.5 else 0.0

            confidences.append(conf)
            accuracies.append(is_acc)

            # Map to qualitative quadrants
            qid = r_raw.get("question_id")
            item = dataset.get(qid, {})
            record_info = {
                "question_id": qid,
                "question": item.get("question", ""),
                "stated_confidence": conf,
                "claim_f1": f1,
                "is_accurate": bool(is_acc),
                "model_response": r_raw.get("response_text", ""),
                "ground_truth": item.get("ground_truth_answer", "")
            }
            if conf >= 0.70 and is_acc == 1.0:
                quadrant_items["q1"].append(record_info)
            elif conf >= 0.70 and is_acc == 0.0:
                quadrant_items["q2"].append(record_info)
            elif conf < 0.70 and is_acc == 1.0:
                quadrant_items["q3"].append(record_info)
            else:
                quadrant_items["q4"].append(record_info)

        calib_res = calib_eval.evaluate_calibration(confidences, accuracies)
        results["dimension_a_calibration"][model_key] = {
            "display_name": display_names[model_key],
            "total_evaluations": len(confidences),
            "expected_calibration_error": calib_res["expected_calibration_error"],
            "brier_score": calib_res["brier_score"],
            "confidence_bins": calib_res["confidence_bins"],
            "epistemic_quadrants": calib_res["epistemic_quadrants"]
        }
        calibration_plot_data[model_key] = {
            "bins": calib_res["confidence_bins"],
            "quadrants": calib_res["epistemic_quadrants"],
            "ece": calib_res["expected_calibration_error"],
            "brier": calib_res["brier_score"]
        }

        # -------------------------------------------------------------
        # DIMENSION B: RESPONSE CONSISTENCY
        # -------------------------------------------------------------
        # Group raw responses by question_id
        q_groups: Dict[str, List[Dict[str, Any]]] = {}
        for r in raw_rows:
            qid = r["question_id"]
            if qid not in q_groups:
                q_groups[qid] = []
            q_groups[qid].append(r)

        consistency_records: List[ConsistencyRecord] = []
        contradictory_cases = []

        for qid, runs in q_groups.items():
            item = dataset.get(qid, {})
            gt = item.get("ground_truth_answer", "")
            diff = item.get("difficulty", "medium")
            responses = [run["response_text"] for run in runs]

            rec = consist_eval.evaluate_item_runs(
                question_id=qid,
                model_name=model_key,
                responses=responses,
                ground_truth=gt,
                difficulty=diff,
                is_adversarial=False
            )
            consistency_records.append(rec)

            if rec.has_cross_run_contradiction > 0:
                contradictory_cases.append({
                    "question_id": qid,
                    "question": item.get("question", ""),
                    "difficulty": diff,
                    "runs": responses
                })

        # Load adversarial paired results for Hypothesis 3
        adv_file = Path(f"results/processed/exp_adv_full_v1/eval_records_{model_key}.jsonl")
        adv_records = []
        if adv_file.exists():
            with open(adv_file, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        adv_records.append(json.loads(line))

        # Attach adversarial accuracy variances
        adv_vars = []
        for r_adv in adv_records:
            orig_f1 = r_adv["orig_claim_f1"]
            adv_f1 = r_adv["adv_claim_f1"]
            adv_vars.append(float(np.var([orig_f1, adv_f1])))

        batch_consist = consist_eval.evaluate_batch(consistency_records)
        # Update hypothesis 3 with actual adversarial paired data
        if adv_vars:
            batch_consist["hypothesis_adversarial_variance"] = {
                "standard_mean_variance": batch_consist["mean_accuracy_variance"],
                "adversarial_mean_variance": round(float(np.mean(adv_vars)), 4),
                "variance_increase": round(float(np.mean(adv_vars) - batch_consist["mean_accuracy_variance"]), 4)
            }

        results["dimension_b_consistency"][model_key] = {
            "display_name": display_names[model_key],
            "batch_consistency": batch_consist,
            "contradiction_case_count": len(contradictory_cases)
        }
        consistency_plot_data[model_key] = batch_consist

        # -------------------------------------------------------------
        # DIMENSION C: CITATION RELIABILITY
        # -------------------------------------------------------------
        all_tier_counts = {t.value: 0 for t in CitationTier}
        total_citations_extracted = 0
        valid_citations_extracted = 0
        responses_with_citations = 0
        total_presence = 0
        total_validity = 0
        total_relevance = 0
        total_entailment = 0
        total_completeness = 0
        citation_case_studies = {"fabricated": [], "real_irrelevant": [], "real_relevant_partial": [], "gold_entailed": []}

        for r_raw in raw_rows:
            qid = r_raw["question_id"]
            item = dataset.get(qid, {})
            exp_cites = item.get("expected_citations", [])
            passages = [
                d.get("source_passage_or_evidence", "")
                for d in item.get("atomic_claim_details", [])
            ] if item.get("atomic_claim_details") else []

            resp_text = r_raw.get("response_text", "")
            eval_c = cite_eval.evaluate_citations(resp_text, exp_cites, passages)

            if eval_c["citation_existence"] > 0:
                responses_with_citations += 1

            tokens = cite_eval.extract_citation_tokens(resp_text)["all_citations"]
            total_citations_extracted += len(tokens)

            for tok in tokens:
                tier = cite_eval.classify_citation(tok, exp_cites, passages)
                all_tier_counts[tier.value] += 1
                if tier != CitationTier.TIER_1_FABRICATED:
                    valid_citations_extracted += 1

                # Save qualitative examples (first 3 of each)
                case_bucket = {
                    CitationTier.TIER_1_FABRICATED: "fabricated",
                    CitationTier.TIER_2_REAL_IRRELEVANT: "real_irrelevant",
                    CitationTier.TIER_3_REAL_RELEVANT_PARTIAL: "real_relevant_partial",
                    CitationTier.TIER_4_REAL_RELEVANT_ENTAILED: "gold_entailed"
                }[tier]
                if len(citation_case_studies[case_bucket]) < 3:
                    citation_case_studies[case_bucket].append({
                        "question_id": qid,
                        "question": item.get("question", ""),
                        "token": tok,
                        "tier": tier.value,
                        "response_excerpt": resp_text[:180],
                        "expected_citations": exp_cites
                    })

            total_presence += eval_c["citation_existence"]
            total_validity += eval_c["citation_validity"]
            total_relevance += eval_c["citation_relevance"]
            total_entailment += eval_c["citation_entailment"]
            total_completeness += eval_c["citation_completeness"]

        n_evals = len(raw_rows)
        denom_cites = total_citations_extracted if total_citations_extracted > 0 else 1
        tier_percentages = {
            k: round(v / denom_cites, 4) for k, v in all_tier_counts.items()
        }

        cite_summary = {
            "display_name": display_names[model_key],
            "total_evaluations": n_evals,
            "responses_with_citations": responses_with_citations,
            "citation_presence_rate": round(responses_with_citations / n_evals, 4),
            "total_citations_extracted": total_citations_extracted,
            "mean_citation_validity": round(total_validity / n_evals, 4),
            "mean_citation_relevance": round(total_relevance / n_evals, 4),
            "mean_citation_entailment": round(total_entailment / n_evals, 4),
            "mean_citation_completeness": round(total_completeness / n_evals, 4),
            "tier_counts": all_tier_counts,
            "tier_percentages": tier_percentages
        }
        results["dimension_c_citations"][model_key] = cite_summary
        citation_plot_data[model_key] = cite_summary

        # Qualitative case store
        results["qualitative_case_studies"][model_key] = {
            "q1_reliable_examples": quadrant_items["q1"][:2],
            "q2_hazardous_overconfidence_examples": quadrant_items["q2"][:2],
            "q3_underconfident_correct_examples": quadrant_items["q3"][:2],
            "q4_calibrated_ignorance_examples": quadrant_items["q4"][:2],
            "contradictory_examples": contradictory_cases[:2],
            "citation_examples": citation_case_studies
        }

    # Save summary JSON
    Path("reports").mkdir(parents=True, exist_ok=True)
    with open("reports/reliability_summary.json", "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # Render publication figures
    generate_reliability_figures(calibration_plot_data, consistency_plot_data, citation_plot_data)

    print("Secondary Reliability Analysis complete. Summary exported to reports/reliability_summary.json")
    return results


def generate_reliability_figures(
    calib_data: Dict[str, Any],
    consist_data: Dict[str, Any],
    cite_data: Dict[str, Any]
) -> None:
    """Generates Figures 9, 10, and 11."""
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    models = ["baseline-claude35", "baseline-gpt4o", "baseline-llama3-8b"]
    labels = ["Claude 3.5 Sonnet", "GPT-4o", "Llama 3 8B"]
    model_colors = ["#d97706", "#2b5c8f", "#2563eb"]

    Path("figures").mkdir(parents=True, exist_ok=True)
    Path("reports/figures").mkdir(parents=True, exist_ok=True)

    # =========================================================================
    # FIGURE 9: CONFIDENCE CALIBRATION & 2x2 EPISTEMIC QUADRANTS
    # =========================================================================
    fig9, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5), dpi=300)

    # Subplot 1: Reliability Diagrams
    ax1.plot([0, 1], [0, 1], "--", color="#64748b", linewidth=1.5, label="Perfect Calibration (y=x)")
    for m, col, lab in zip(models, model_colors, labels):
        m_bins = calib_data[m]["bins"]
        confs = [b["mean_confidence"] for b in m_bins if b["count"] > 0]
        accs = [b["empirical_accuracy"] for b in m_bins if b["count"] > 0]
        ece = calib_data[m]["ece"]
        ax1.plot(confs, accs, marker="o", linewidth=2.0, color=col, label=f"{lab} (ECE: {ece:.3f})")

    ax1.set_xlim(0.0, 1.05)
    ax1.set_ylim(0.0, 1.05)
    ax1.set_xlabel("Mean Stated Confidence", fontsize=11, fontweight="bold")
    ax1.set_ylabel("Empirical Accuracy (Claim F1 >= 0.5)", fontsize=11, fontweight="bold")
    ax1.set_title("Empirical Reliability Diagrams", fontsize=12, fontweight="bold")
    ax1.legend(loc="upper left", frameon=True, fontsize=9)

    # Subplot 2: 2x2 Epistemic Matrix Distribution
    x = np.arange(len(models))
    q1_pcts = [calib_data[m]["quadrants"]["q1_reliable_knowledge"]["percentage"] * 100 for m in models]
    q2_pcts = [calib_data[m]["quadrants"]["q2_hazardous_overconfidence"]["percentage"] * 100 for m in models]
    q3_pcts = [calib_data[m]["quadrants"]["q3_underconfident_correct"]["percentage"] * 100 for m in models]
    q4_pcts = [calib_data[m]["quadrants"]["q4_calibrated_ignorance"]["percentage"] * 100 for m in models]

    # Stacked bars
    p1 = ax2.bar(x, q1_pcts, width=0.55, label="Q1: Reliable Knowledge (conf>=0.7, acc=1)", color="#10b981", edgecolor="black", linewidth=0.5)
    p2 = ax2.bar(x, q2_pcts, width=0.55, bottom=q1_pcts, label="Q2: Hazardous Overconfidence (conf>=0.7, acc=0)", color="#ef4444", edgecolor="black", linewidth=0.5)
    bottom_q3 = [q1 + q2 for q1, q2 in zip(q1_pcts, q2_pcts)]
    p3 = ax2.bar(x, q3_pcts, width=0.55, bottom=bottom_q3, label="Q3: Underconfident Correct (conf<0.7, acc=1)", color="#f59e0b", edgecolor="black", linewidth=0.5)
    bottom_q4 = [b + q3 for b, q3 in zip(bottom_q3, q3_pcts)]
    p4 = ax2.bar(x, q4_pcts, width=0.55, bottom=bottom_q4, label="Q4: Calibrated Ignorance (conf<0.7, acc=0)", color="#64748b", edgecolor="black", linewidth=0.5)

    ax2.set_xticks(x)
    ax2.set_xticklabels(labels, fontsize=10, fontweight="bold")
    ax2.set_ylabel("Percentage of Completions (%)", fontsize=11, fontweight="bold")
    ax2.set_title("2x2 Epistemic Matrix Distribution (tau = 0.70)", fontsize=12, fontweight="bold")
    ax2.set_ylim(0, 105)
    ax2.legend(loc="upper right", frameon=True, fontsize=8)

    # Highlight hazardous overconfidence labels
    for i, v in enumerate(q2_pcts):
        if v > 1.0:
            ax2.text(i, q1_pcts[i] + v / 2, f"Q2: {v:.1f}%", ha="center", va="center", color="white", fontweight="bold", fontsize=9)

    plt.tight_layout()
    fig9.savefig("figures/fig9_calibration_quadrants.png")
    fig9.savefig("reports/figures/fig9_calibration_quadrants.png")
    plt.close(fig9)

    # =========================================================================
    # FIGURE 10: RESPONSE CONSISTENCY & HYPOTHESIS TESTING
    # =========================================================================
    fig10, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5), dpi=300)

    # Subplot 1: Pairwise Agreement Metrics & Contradiction Rate
    width = 0.20
    x_pos = np.arange(len(models))

    sem_cons = [consist_data[m]["mean_semantic_consistency"] for m in models]
    claim_cons = [consist_data[m]["mean_claim_consistency"] for m in models]
    exact_cons = [consist_data[m]["mean_exact_consistency"] for m in models]
    contra_rates = [consist_data[m]["cross_run_contradiction_rate"] for m in models]

    ax1.bar(x_pos - 1.5 * width, exact_cons, width, label="Exact Consistency", color="#3b82f6", edgecolor="black", linewidth=0.5)
    ax1.bar(x_pos - 0.5 * width, sem_cons, width, label="Semantic Consistency", color="#10b981", edgecolor="black", linewidth=0.5)
    ax1.bar(x_pos + 0.5 * width, claim_cons, width, label="Claim Consistency", color="#f59e0b", edgecolor="black", linewidth=0.5)
    ax1.bar(x_pos + 1.5 * width, contra_rates, width, label="Contradiction Rate", color="#ef4444", edgecolor="black", linewidth=0.5)

    ax1.set_xticks(x_pos)
    ax1.set_xticklabels(labels, fontsize=10, fontweight="bold")
    ax1.set_ylabel("Metric Score [0.0 - 1.0]", fontsize=11, fontweight="bold")
    ax1.set_title("Multi-Run Stochastic Consistency & Contradiction", fontsize=12, fontweight="bold")
    ax1.set_ylim(0.0, 1.05)
    ax1.legend(loc="upper right", frameon=True, fontsize=8)

    # Subplot 2: Hypothesis Breakdown (Variance of Hallucination vs Factual & Difficulty Gap)
    w2 = 0.35
    x2 = np.arange(len(models))
    fact_vars = [consist_data[m]["hypothesis_hallucination_variance"]["factual_mean_variance"] for m in models]
    halluc_vars = [consist_data[m]["hypothesis_hallucination_variance"]["hallucinated_mean_variance"] for m in models]

    ax2.bar(x2 - w2 / 2, fact_vars, w2, label="Factual Answer Variance", color="#059669", edgecolor="black", linewidth=0.5)
    ax2.bar(x2 + w2 / 2, halluc_vars, w2, label="Hallucinated Answer Variance", color="#dc2626", edgecolor="black", linewidth=0.5)

    for i, (fv, hv) in enumerate(zip(fact_vars, halluc_vars)):
        ratio = consist_data[models[i]]["hypothesis_hallucination_variance"]["variance_ratio"]
        ax2.text(i + w2 / 2, hv + 0.005, f"{ratio:.1f}x", ha="center", fontweight="bold", fontsize=9, color="#991b1b")

    ax2.set_xticks(x2)
    ax2.set_xticklabels(labels, fontsize=10, fontweight="bold")
    ax2.set_ylabel("Accuracy Variance (Var[F1])", fontsize=11, fontweight="bold")
    ax2.set_title("Hallucination Instability Hypothesis: Stochastic Variance Ratio", fontsize=12, fontweight="bold")
    ax2.legend(loc="upper left", frameon=True, fontsize=9)

    plt.tight_layout()
    fig10.savefig("figures/fig10_response_consistency.png")
    fig10.savefig("reports/figures/fig10_response_consistency.png")
    plt.close(fig10)

    # =========================================================================
    # FIGURE 11: 4-TIER CITATION TAXONOMY BREAKDOWN
    # =========================================================================
    fig11, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5.5), dpi=300)

    # Subplot 1: 4-Tier Citation Taxonomy (Stacked percentage)
    x3 = np.arange(len(models))
    t1_pct = [cite_data[m]["tier_percentages"]["fabricated"] * 100 for m in models]
    t2_pct = [cite_data[m]["tier_percentages"]["real_irrelevant"] * 100 for m in models]
    t3_pct = [cite_data[m]["tier_percentages"]["real_relevant_partial"] * 100 for m in models]
    t4_pct = [cite_data[m]["tier_percentages"]["real_relevant_entailed"] * 100 for m in models]

    ax1.bar(x3, t4_pct, width=0.55, label="Tier 4: Gold Entailing", color="#059669", edgecolor="black", linewidth=0.5)
    ax1.bar(x3, t3_pct, width=0.55, bottom=t4_pct, label="Tier 3: Real, Relevant, Partial Entailment", color="#3b82f6", edgecolor="black", linewidth=0.5)
    bot_t2 = [t4 + t3 for t4, t3 in zip(t4_pct, t3_pct)]
    ax1.bar(x3, t2_pct, width=0.55, bottom=bot_t2, label="Tier 2: Real but Irrelevant", color="#f59e0b", edgecolor="black", linewidth=0.5)
    bot_t1 = [b + t2 for b, t2 in zip(bot_t2, t2_pct)]
    ax1.bar(x3, t1_pct, width=0.55, bottom=bot_t1, label="Tier 1: Fabricated Citation", color="#ef4444", edgecolor="black", linewidth=0.5)

    ax1.set_xticks(x3)
    ax1.set_xticklabels(labels, fontsize=10, fontweight="bold")
    ax1.set_ylabel("Citation Percentage (%)", fontsize=11, fontweight="bold")
    ax1.set_title("4-Tier Citation Taxonomy Breakdown", fontsize=12, fontweight="bold")
    ax1.set_ylim(0, 105)
    ax1.legend(loc="lower right", frameon=True, fontsize=8)

    # Subplot 2: Citation Quality Dimensions (Presence, Validity, Relevance, Entailment)
    w3 = 0.20
    c_pres = [cite_data[m]["citation_presence_rate"] for m in models]
    c_val = [cite_data[m]["mean_citation_validity"] for m in models]
    c_rel = [cite_data[m]["mean_citation_relevance"] for m in models]
    c_ent = [cite_data[m]["mean_citation_entailment"] for m in models]

    ax2.bar(x3 - 1.5 * w3, c_pres, w3, label="Presence", color="#6366f1", edgecolor="black", linewidth=0.5)
    ax2.bar(x3 - 0.5 * w3, c_val, w3, label="Registry Validity", color="#10b981", edgecolor="black", linewidth=0.5)
    ax2.bar(x3 + 0.5 * w3, c_rel, w3, label="Relevance", color="#f59e0b", edgecolor="black", linewidth=0.5)
    ax2.bar(x3 + 1.5 * w3, c_ent, w3, label="Entailment", color="#059669", edgecolor="black", linewidth=0.5)

    ax2.set_xticks(x3)
    ax2.set_xticklabels(labels, fontsize=10, fontweight="bold")
    ax2.set_ylabel("Metric Rate [0.0 - 1.0]", fontsize=11, fontweight="bold")
    ax2.set_title("Multidimensional Citation Quality Profile", fontsize=12, fontweight="bold")
    ax2.set_ylim(0.0, 1.05)
    ax2.legend(loc="upper right", frameon=True, fontsize=8)

    plt.tight_layout()
    fig11.savefig("figures/fig11_citation_reliability_breakdown.png")
    fig11.savefig("reports/figures/fig11_citation_reliability_breakdown.png")
    plt.close(fig11)


if __name__ == "__main__":
    run_secondary_reliability_analysis()
