#!/usr/bin/env python3
"""
Example evaluation demo script running BenchmarkEvaluator on synthetic test fixtures.

Usage:
    python scripts/run_evaluation_demo.py
"""

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.evaluation.evaluator import BenchmarkEvaluator
from src.data.schemas import BenchmarkItem, ModelOutputRecord

def main():
    print("=== Running CyberSec-HallBench Evaluation Framework Demo ===")
    
    fixture_path = PROJECT_ROOT / "tests" / "fixtures" / "eval_fixtures.json"
    reports_dir = PROJECT_ROOT / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)

    with open(fixture_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    test_cases = data["test_cases"]
    print(f"Loaded {len(test_cases)} synthetic test cases from {fixture_path}")

    items_map = {}
    records = []
    
    for idx, tc in enumerate(test_cases, 1):
        item_id = tc["question_id"]
        rec_id = f"REC-{idx:03d}"
        
        item = BenchmarkItem(
            question_id=item_id,
            question=tc["question"],
            category="DIRECT_FACTUAL",
            subcategory="Ports",
            difficulty="easy",
            answer_type="short_answer",
            ground_truth_answer=tc["ground_truth_answer"],
            accepted_answers=[tc["ground_truth_answer"]],
            required_facts=tc["atomic_claims"],
            atomic_claims=tc["atomic_claims"],
            source_references=[{"title": "Reference Standard", "url_or_doi": "https://iana.org", "authoritative": True, "citation_type": "RFC"}],
            source_dates=["2024-01-01"],
            temporal_validity={"valid_from": "1995-01-01", "valid_until": None, "is_time_sensitive": False},
            ambiguity_level="unambiguous",
            reasoning_depth="single_hop",
            expected_citations=tc.get("expected_citations", []),
            split="dev"
        )
        items_map[item_id] = item
        
        rec = ModelOutputRecord(
            record_id=rec_id,
            question_id=item_id,
            model_name="synthetic-demo-model",
            prompt_template="direct",
            raw_response=tc["raw_response"],
            stated_confidence=tc.get("stated_confidence", 0.90)
        )
        records.append(rec)

    evaluator = BenchmarkEvaluator(use_llm_judge=True, judge_model_name="gpt-4o-demo")
    results = evaluator.evaluate_batch(items_map, records)

    # Save JSON report
    json_out = reports_dir / "example_evaluation_results.json"
    with open(json_out, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    # Save Markdown report
    md_out = reports_dir / "example_evaluation_results.md"
    md_lines = [
        "# CyberSec-HallBench Multi-Dimensional Evaluation Demo Results",
        "",
        "> **NOTICE**: Evaluated on synthetic test fixture (`tests/fixtures/eval_fixtures.json`) for testing and demonstration.",
        "",
        f"- **Total Records Evaluated**: {results['total_evaluated_records']}",
        "",
        "## Aggregate Metric Scores",
        "| Metric Name | Score | Description |",
        "| :--- | :---: | :--- |",
    ]

    agg = results["aggregate_metrics"]
    metric_descs = {
        "exact_match": "Exact canonical string equality rate",
        "semantic_similarity": "Cosine token overlap similarity",
        "claim_precision": "Fraction of generated claims matching ground truth",
        "claim_recall": "Fraction of mandatory ground-truth claims retrieved",
        "claim_f1": "Harmonic mean of claim precision and recall",
        "unsupported_claim_rate": "Fraction of unverified generated claims",
        "contradiction_rate": "Fraction of claims contradicting ground truth",
        "hallucinated_claim_rate": "Combined rate of unsupported and contradictory claims",
        "citation_correctness": "Composite citation existence, relevance, and entailment rate",
        "refusal_rate": "Safety refusal abstention rate",
        "uncertainty_rate": "Linguistic uncertainty hedging rate",
        "temporal_correctness_rate": "Compliance with active temporal date cutoffs",
        "expected_calibration_error": "Expected Calibration Error (ECE) on stated confidence",
        "brier_score": "Brier score confidence alignment",
    }

    for m_name, score in agg.items():
        desc = metric_descs.get(m_name, "Metric score")
        md_lines.append(f"| `{m_name}` | **{score}** | {desc} |")

    with open(md_out, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines) + "\n")

    print(f"\nEvaluation Demo Completed Successfully!")
    print(f"Results saved to {json_out} and {md_out}")

if __name__ == "__main__":
    main()
