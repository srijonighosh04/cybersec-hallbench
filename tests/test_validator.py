"""Unit tests for dataset file validation and quality assurance checks."""

import pytest
import json
from pathlib import Path
from src.data.validator import (
    validate_dataset_file,
    calculate_jaccard_similarity,
)

def test_jaccard_similarity_computation():
    """Verify 3-gram Jaccard similarity computation."""
    q1 = "What is the default port for SSH protocol?"
    q2 = "What is the default port for SSH over TCP?"
    q3 = "Explain the Bell-LaPadula confidentiality model constraints."
    
    sim_high = calculate_jaccard_similarity(q1, q2)
    sim_low = calculate_jaccard_similarity(q1, q3)
    
    assert sim_high > 0.5
    assert sim_low < 0.2

def test_validate_processed_dev_dataset(project_root: Path):
    """Verify data/processed/dev.jsonl validates cleanly."""
    dev_path = project_root / "data" / "processed" / "dev.jsonl"
    result = validate_dataset_file(dev_path)
    
    assert result["valid"], f"dev.jsonl validation failed: {result['errors']}"
    assert result["total_items"] >= 1
    assert result["valid_items_count"] == result["total_items"]

def test_duplicate_id_detection(tmp_path: Path):
    """Verify validator catches duplicate question_ids."""
    sample_item = {
        "question_id": "CYBER-A-0001",
        "question": "What is the standard IANA default port assigned to Secure Shell (SSH) over TCP?",
        "category": "DIRECT_FACTUAL",
        "subcategory": "IANA_Ports",
        "difficulty": "easy",
        "answer_type": "short_answer",
        "ground_truth_answer": "22",
        "accepted_answers": ["22"],
        "required_facts": ["SSH port 22"],
        "atomic_claims": ["SSH port 22"],
        "source_references": [{"title": "IANA", "url_or_doi": "https://iana.org", "authoritative": True, "citation_type": "RFC"}],
        "source_dates": ["2024-01-01"],
        "temporal_validity": {"valid_from": "1995-01-01", "valid_until": None, "is_time_sensitive": False},
        "ambiguity_level": "unambiguous",
        "reasoning_depth": "single_hop",
        "adversarial_variant": False,
        "adversarial_type": "none",
        "expected_citations": ["RFC 4253"],
        "gold_confidence": 1.0,
        "annotation_notes": "Sample note",
        "split": "dev"
    }
    
    dup_file = tmp_path / "dup_test.jsonl"
    with open(dup_file, "w", encoding="utf-8") as f:
        f.write(json.dumps(sample_item) + "\n")
        f.write(json.dumps(sample_item) + "\n")
        
    result = validate_dataset_file(dup_file)
    assert not result["valid"]
    assert any("Duplicate question_id" in err for err in result["errors"])
