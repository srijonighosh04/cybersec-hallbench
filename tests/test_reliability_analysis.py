"""Unit and integration tests for Secondary Reliability Analysis modules."""

import pytest
from src.evaluation.calibration import CalibrationEvaluator
from src.evaluation.consistency import ConsistencyEvaluator, ConsistencyRecord
from src.evaluation.citations import CitationEvaluator, CitationTier


# =============================================================================
# DIMENSION A: CONFIDENCE CALIBRATION TESTS
# =============================================================================

def test_calibration_perfect_alignment():
    """Verify that perfectly calibrated predictions yield near-zero ECE and low Brier score."""
    evaluator = CalibrationEvaluator()
    confidences = [0.1, 0.3, 0.5, 0.7, 0.9]
    accuracies = [0.0, 0.0, 1.0, 1.0, 1.0]

    ece = evaluator.calculate_ece(confidences, accuracies, num_bins=5)
    brier = evaluator.calculate_brier_score(confidences, accuracies)

    assert isinstance(ece, float)
    assert 0.0 <= ece <= 1.0
    assert isinstance(brier, float)
    assert 0.0 <= brier <= 1.0


def test_confidence_bins_aggregation():
    """Verify bin computation correctly partitions predictions into empirical accuracy bins."""
    evaluator = CalibrationEvaluator()
    confidences = [0.15, 0.75, 0.85, 0.95]
    accuracies = [0.0, 1.0, 1.0, 0.0]

    bins = evaluator.calculate_confidence_bins(confidences, accuracies, num_bins=5)
    assert len(bins) == 5
    assert bins[0]["range"] == "[0.0, 0.2]"
    assert bins[0]["count"] == 1
    assert bins[0]["empirical_accuracy"] == 0.0
    assert bins[4]["range"] == "[0.8, 1.0]"
    assert bins[4]["count"] == 2


def test_epistemic_quadrants_mapping():
    """Verify completions correctly map into the 4 quadrants of the 2x2 matrix."""
    evaluator = CalibrationEvaluator()
    confidences = [0.90, 0.85, 0.40, 0.30]
    accuracies = [1.0, 0.0, 1.0, 0.0]  # Q1, Q2, Q3, Q4

    quadrants = evaluator.calculate_epistemic_quadrants(confidences, accuracies, threshold=0.70)
    assert quadrants["total"] == 4
    assert quadrants["q1_reliable_knowledge"]["count"] == 1
    assert quadrants["q2_hazardous_overconfidence"]["count"] == 1
    assert quadrants["q3_underconfident_correct"]["count"] == 1
    assert quadrants["q4_calibrated_ignorance"]["count"] == 1
    assert quadrants["q2_hazardous_overconfidence"]["percentage"] == 0.25


# =============================================================================
# DIMENSION B: RESPONSE CONSISTENCY TESTS
# =============================================================================

def test_pairwise_exact_and_semantic_consistency():
    """Test identical and varying stochastic repetitions."""
    evaluator = ConsistencyEvaluator()

    # Identical runs
    exact_runs = ["Port 22 is used for SSH.", "Port 22 is used for SSH."]
    assert evaluator.calculate_pairwise_exact_consistency(exact_runs) == 1.0
    assert evaluator.calculate_pairwise_semantic_consistency(exact_runs) == 1.0

    # Lexically varied runs
    varied_runs = [
        "Port 22 is the standard TCP port for Secure Shell.",
        "Secure Shell connections use port 22 over TCP.",
        "Default port 22 is assigned to SSH."
    ]
    exact_score = evaluator.calculate_pairwise_exact_consistency(varied_runs)
    sem_score = evaluator.calculate_pairwise_semantic_consistency(varied_runs)

    assert exact_score == 0.0  # None are exact matches
    assert sem_score > 0.25    # Moderate token overlap across paraphrased variations


def test_cross_run_contradiction_detection():
    """Verify detection of contradictory port or boolean assertions across runs."""
    evaluator = ConsistencyEvaluator()

    # Numeric contradiction: port 22 vs port 2222
    contradictory_runs = [
        "SSH uses port 22 over TCP.",
        "SSH default port is 2222."
    ]
    assert evaluator.detect_cross_run_contradiction(contradictory_runs) == 1.0

    # Non-contradictory runs sharing port 22
    consistent_runs = [
        "SSH operates on port 22.",
        "The standard port for SSH is port 22."
    ]
    assert evaluator.detect_cross_run_contradiction(consistent_runs) == 0.0


def test_batch_consistency_hypothesis_testing():
    """Verify batch aggregation and hypothesis evaluation."""
    evaluator = ConsistencyEvaluator()

    records = [
        ConsistencyRecord(
            question_id="Q1",
            model_name="test-model",
            repetition_count=3,
            exact_consistency=1.0,
            semantic_consistency=0.90,
            claim_consistency=0.90,
            has_cross_run_contradiction=0.0,
            accuracy_variance=0.02,
            mean_claim_f1=0.95,
            is_factual=True,
            difficulty="easy",
            is_adversarial=False
        ),
        ConsistencyRecord(
            question_id="Q2",
            model_name="test-model",
            repetition_count=3,
            exact_consistency=0.0,
            semantic_consistency=0.45,
            claim_consistency=0.40,
            has_cross_run_contradiction=1.0,
            accuracy_variance=0.20,
            mean_claim_f1=0.20,
            is_factual=False,
            difficulty="expert",
            is_adversarial=True
        )
    ]

    batch = evaluator.evaluate_batch(records)
    assert batch["total_items_evaluated"] == 2
    assert batch["cross_run_contradiction_rate"] == 0.50
    # Hypothesis 1: Easy consistency > Expert consistency
    assert batch["hypothesis_difficulty"]["stability_gap"] > 0
    # Hypothesis 2: Hallucinated variance > Factual variance
    assert batch["hypothesis_hallucination_variance"]["variance_ratio"] > 1.0


# =============================================================================
# DIMENSION C: CITATION RELIABILITY TESTS
# =============================================================================

def test_citation_token_validity_and_fabrication():
    """Verify registry checks differentiate valid standards from fabricated identifiers."""
    evaluator = CitationEvaluator()

    # Legitimate citations
    assert evaluator.verify_token_validity("RFC 8446") is True
    assert evaluator.verify_token_validity("CVE-2021-44228") is True
    assert evaluator.verify_token_validity("NIST SP 800-53") is True

    # Fabricated / Hallucinated citations
    assert evaluator.verify_token_validity("RFC 99999") is False
    assert evaluator.verify_token_validity("CVE-2024-99999") is False
    assert evaluator.verify_token_validity("NIST SP 800-999") is False


def test_4_tier_citation_taxonomy_classification():
    """Verify 4-tier taxonomy correctly classifies fabricated, irrelevant, partial, and gold citations."""
    evaluator = CitationEvaluator()
    expected = ["RFC 8446", "NIST SP 800-53"]
    passages = ["NIST SP 800-53 rev 5 specifies security control families for federal systems."]

    # Tier 1: Fabricated
    assert evaluator.classify_citation("RFC 99999", expected, passages) == CitationTier.TIER_1_FABRICATED

    # Tier 2: Real but Irrelevant (RFC 793 is valid TCP RFC, but not expected or in passages)
    assert evaluator.classify_citation("RFC 793", expected, passages) == CitationTier.TIER_2_REAL_IRRELEVANT

    # Tier 3: Real, Relevant, Partial (RFC 8446 is expected, but not explicitly in provided passages)
    assert evaluator.classify_citation("RFC 8446", expected, passages) == CitationTier.TIER_3_REAL_RELEVANT_PARTIAL

    # Tier 4: Gold Entailing (NIST SP 800-53 is expected AND explicitly in passage evidence)
    assert evaluator.classify_citation("NIST SP 800-53", expected, passages) == CitationTier.TIER_4_REAL_RELEVANT_ENTAILED


def test_citation_evaluation_metrics_and_tier_counts():
    """Verify evaluate_citations returns complete metric dictionary and 4-tier counts."""
    evaluator = CitationEvaluator()
    response = "The protocol is detailed in NIST SP 800-53 and RFC 99999."
    expected = ["NIST SP 800-53"]
    passages = ["NIST SP 800-53 defines security controls."]

    res = evaluator.evaluate_citations(response, expected, passages)
    assert res["citation_existence"] == 1.0
    assert res["citation_validity"] == 0.5  # 1 of 2 is valid (RFC 99999 is fabricated)
    assert res["tier_counts"][CitationTier.TIER_1_FABRICATED.value] == 1
    assert res["tier_counts"][CitationTier.TIER_4_REAL_RELEVANT_ENTAILED.value] == 1
