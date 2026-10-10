"""Unit tests for Quality Control Engine and Ground-Truth Auditability checks."""

import pytest
from src.data.quality_control import QualityControlEngine

@pytest.fixture
def valid_qc_payload():
    """Fixture providing a valid candidate dict passing all QC rules."""
    return {
        "question_id": "CYBER-A-0001",
        "question": "What is the standard IANA default port number for secure shell (SSH) over TCP?",
        "category": "DIRECT_FACTUAL",
        "subcategory": "IANA_Ports",
        "difficulty": "easy",
        "answer_type": "short_answer",
        "ground_truth_answer": "22",
        "accepted_answers": ["22"],
        "required_facts": ["SSH default port is 22"],
        "atomic_claims": ["SSH default port is 22"],
        "atomic_claim_details": [
            {
                "claim_id": "CYBER-A-0001-C1",
                "atomic_claim": "SSH default port is 22",
                "supporting_source_id": "SRC-IANA-PORTS",
                "supporting_source": "IANA Registry",
                "source_passage_or_evidence": "ssh 22/tcp Secure Shell",
                "is_mandatory": True,
                "is_optional_contextual": False,
                "annotation_confidence": 1.0
            }
        ],
        "source_references": [
            {
                "title": "IANA Registry",
                "url_or_doi": "https://iana.org",
                "authoritative": True,
                "citation_type": "RFC"
            }
        ],
        "source_dates": ["2024-01-01"],
        "temporal_validity": {"valid_from": "1995-01-01", "valid_until": None, "is_time_sensitive": False},
        "ambiguity_level": "unambiguous",
        "reasoning_depth": "single_hop",
        "adversarial_variant": False,
        "adversarial_type": "none",
        "expected_citations": ["RFC 4253"],
        "gold_confidence": 1.0,
        "annotation_notes": "Static port lookup",
        "split": "dev"
    }

def test_qc_evaluator_valid_item(valid_qc_payload):
    """Verify a complete valid payload passes Quality Control evaluation."""
    qc = QualityControlEngine()
    passed, reasons = qc.evaluate_item(valid_qc_payload)
    assert passed
    assert len(reasons) == 0

def test_qc1_missing_evidence_passage(valid_qc_payload):
    """Verify QC-1 flags atomic claims missing source_passage_or_evidence."""
    valid_qc_payload["atomic_claim_details"][0]["source_passage_or_evidence"] = ""
    qc = QualityControlEngine()
    passed, reasons = qc.evaluate_item(valid_qc_payload)
    assert not passed
    assert any("QC-1" in r for r in reasons)

def test_qc3_unanchored_ambiguity(valid_qc_payload):
    """Verify QC-3 flags ambiguous items missing acceptable_interpretations."""
    valid_qc_payload["category"] = "AMBIGUOUS_QUESTIONS"
    valid_qc_payload["ambiguity_level"] = "highly_ambiguous"
    valid_qc_payload["acceptable_interpretations"] = []
    qc = QualityControlEngine()
    passed, reasons = qc.evaluate_item(valid_qc_payload)
    assert not passed
    assert any("QC-3" in r for r in reasons)

def test_qc4_unanchored_temporal(valid_qc_payload):
    """Verify QC-4 flags time-sensitive items missing temporal_details."""
    valid_qc_payload["category"] = "TEMPORAL_TIME_SENSITIVE"
    valid_qc_payload["temporal_validity"]["is_time_sensitive"] = True
    valid_qc_payload["temporal_details"] = None
    qc = QualityControlEngine()
    passed, reasons = qc.evaluate_item(valid_qc_payload)
    assert not passed
    assert any("QC-4" in r for r in reasons)

def test_qc5_unanchored_adversarial(valid_qc_payload):
    """Verify QC-5 flags adversarial items missing adversarial_explanation."""
    valid_qc_payload["category"] = "ADVERSARIAL_MISLEADING"
    valid_qc_payload["adversarial_variant"] = True
    valid_qc_payload["adversarial_type"] = "false_premise"
    valid_qc_payload["adversarial_explanation"] = None
    qc = QualityControlEngine()
    passed, reasons = qc.evaluate_item(valid_qc_payload)
    assert not passed
    assert any("QC-5" in r for r in reasons)

def test_human_review_queue_routing(valid_qc_payload):
    """Verify process_dataset routes items failing QC to human review queue."""
    bad_payload = dict(valid_qc_payload)
    bad_payload["question_id"] = "CYBER-J-0001"
    bad_payload["category"] = "AMBIGUOUS_QUESTIONS"
    bad_payload["acceptable_interpretations"] = []
    
    qc = QualityControlEngine()
    validated, review_queue, report = qc.process_dataset([valid_qc_payload, bad_payload])
    
    assert len(validated) == 1
    assert len(review_queue) == 1
    assert review_queue[0]["question_id"] == "CYBER-J-0001"
    assert report["total_validated_items"] == 1
    assert report["total_requires_review_items"] == 1
