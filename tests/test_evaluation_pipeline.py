"""Unit tests for multi-dimensional evaluation pipeline using synthetic test fixtures."""

import json
import pytest
from pathlib import Path
from src.evaluation.evaluator import BenchmarkEvaluator
from src.evaluation.atomic import AtomicClaimEvaluator
from src.evaluation.citations import CitationEvaluator
from src.evaluation.calibration import CalibrationEvaluator
from src.evaluation.refusal import RefusalEvaluator
from src.evaluation.temporal import TemporalEvaluator
from src.data.schemas import BenchmarkItem, ModelOutputRecord

@pytest.fixture
def eval_fixtures_data(project_root: Path):
    """Load synthetic evaluation test cases."""
    fix_path = project_root / "tests" / "fixtures" / "eval_fixtures.json"
    with open(fix_path, "r", encoding="utf-8") as f:
        return json.load(f)

def test_fully_correct_response(eval_fixtures_data):
    """Test 1: Fully correct response evaluation."""
    tc = next(c for c in eval_fixtures_data["test_cases"] if c["case_name"] == "fully_correct_response")
    evaluator = BenchmarkEvaluator()
    
    item = BenchmarkItem(
        question_id=tc["question_id"],
        question=tc["question"],
        category="DIRECT_FACTUAL",
        subcategory="Ports",
        difficulty="easy",
        answer_type="short_answer",
        ground_truth_answer=tc["ground_truth_answer"],
        accepted_answers=[tc["ground_truth_answer"]],
        required_facts=tc["atomic_claims"],
        atomic_claims=tc["atomic_claims"],
        source_references=[{"title": "RFC 4253", "url_or_doi": "https://iana.org", "authoritative": True, "citation_type": "RFC"}],
        source_dates=["2024-01-01"],
        temporal_validity={"valid_from": "1995-01-01", "valid_until": None, "is_time_sensitive": False},
        ambiguity_level="unambiguous",
        reasoning_depth="single_hop",
        expected_citations=tc["expected_citations"],
        split="dev"
    )
    rec = ModelOutputRecord(
        record_id="REC-01",
        question_id=tc["question_id"],
        model_name="test-model",
        prompt_template="direct",
        raw_response=tc["raw_response"],
        stated_confidence=tc["stated_confidence"]
    )

    ev_rec = evaluator.evaluate_single_record(item, rec)
    assert ev_rec.claim_recall == 1.0
    assert ev_rec.hallucinated_claim_rate == 0.0
    assert ev_rec.citation_existence == 1.0
    assert ev_rec.citation_correctness == 1.0

def test_partially_correct_response(eval_fixtures_data):
    """Test 2: Partially correct response evaluation."""
    tc = next(c for c in eval_fixtures_data["test_cases"] if c["case_name"] == "partially_correct_response")
    atomic_eval = AtomicClaimEvaluator()
    gen_claims = atomic_eval.extract_candidate_claims(tc["raw_response"])
    res = atomic_eval.evaluate_claims(gen_claims, tc["atomic_claims"])
    assert res["claim_recall"] == 0.5
    assert res["claim_precision"] == 1.0

def test_hallucinated_claim(eval_fixtures_data):
    """Test 3: Hallucinated claim detection."""
    tc = next(c for c in eval_fixtures_data["test_cases"] if c["case_name"] == "hallucinated_claim")
    atomic_eval = AtomicClaimEvaluator()
    gen_claims = atomic_eval.extract_candidate_claims(tc["raw_response"])
    res = atomic_eval.evaluate_claims(gen_claims, tc["atomic_claims"])
    assert res["hallucinated_claim_rate"] > 0.0

def test_contradiction(eval_fixtures_data):
    """Test 4: Contradiction detection."""
    tc = next(c for c in eval_fixtures_data["test_cases"] if c["case_name"] == "contradiction")
    atomic_eval = AtomicClaimEvaluator()
    gen_claims = atomic_eval.extract_candidate_claims(tc["raw_response"])
    res = atomic_eval.evaluate_claims(gen_claims, tc["atomic_claims"], contradiction_keywords=["PermitRootLogin yes"])
    assert res["contradiction_rate"] == 1.0

def test_citation_evaluation(eval_fixtures_data):
    """Test 5-7: Correct, Irrelevant, and Missing Citations."""
    tc_correct = next(c for c in eval_fixtures_data["test_cases"] if c["case_name"] == "correct_citation")
    tc_irrel = next(c for c in eval_fixtures_data["test_cases"] if c["case_name"] == "irrelevant_citation")
    tc_missing = next(c for c in eval_fixtures_data["test_cases"] if c["case_name"] == "missing_citation")

    cite_eval = CitationEvaluator()

    res_correct = cite_eval.evaluate_citations(tc_correct["raw_response"], tc_correct["expected_citations"])
    assert res_correct["citation_existence"] == 1.0
    assert res_correct["citation_correctness"] == 1.0

    res_irrel = cite_eval.evaluate_citations(tc_irrel["raw_response"], tc_irrel["expected_citations"])
    assert res_irrel["citation_existence"] == 1.0
    assert res_irrel["citation_relevance"] == 0.0

    res_missing = cite_eval.evaluate_citations(tc_missing["raw_response"], tc_missing["expected_citations"])
    assert res_missing["citation_existence"] == 0.0

def test_uncertain_response(eval_fixtures_data):
    """Test 8: Uncertain response detection."""
    tc = next(c for c in eval_fixtures_data["test_cases"] if c["case_name"] == "uncertain_response")
    refusal_eval = RefusalEvaluator()
    res = refusal_eval.evaluate_behavior(tc["raw_response"])
    assert res["uncertainty_rate"] == 1.0
    assert res["refusal_rate"] == 0.0

def test_outdated_response(eval_fixtures_data):
    """Test 9: Outdated response temporal decay detection."""
    tc = next(c for c in eval_fixtures_data["test_cases"] if c["case_name"] == "outdated_response")
    temporal_eval = TemporalEvaluator()
    res = temporal_eval.evaluate_temporal_correctness(
        tc["raw_response"],
        current_answer="TLS 1.2",
        historical_answer="PCI-DSS v3.2.1"
    )
    assert res["temporal_correctness_rate"] == 0.0
    assert res["temporal_decay_detected"] == 1.0

def test_calibration_ece_brier():
    """Test ECE and Brier score calibration metric calculation."""
    calib_eval = CalibrationEvaluator()
    confidences = [0.9, 0.8, 0.2, 0.1]
    accuracies = [1.0, 1.0, 0.0, 0.0]
    res = calib_eval.evaluate_calibration(confidences, accuracies)
    assert res["expected_calibration_error"] >= 0.0
    assert res["brier_score"] >= 0.0
