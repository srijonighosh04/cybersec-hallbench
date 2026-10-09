"""Unit tests for deduplication engine."""

import pytest
from src.data.deduplication import DeduplicationEngine

def test_exact_md5_deduplication():
    """Verify exact MD5 duplicate items are removed while preserving distinct items."""
    engine = DeduplicationEngine(jaccard_threshold=0.65)
    item1 = {"question_id": "CYBER-A-0001", "question": "What is default port for SSH?"}
    item2 = {"question_id": "CYBER-A-0002", "question": "What is default port for SSH?"} # Exact dup
    item3 = {"question_id": "CYBER-B-0001", "question": "In Bell-LaPadula model, what constraint is imposed by Simple Security?"}

    clean, report = engine.process_items([item1, item2, item3])
    assert len(clean) == 2
    assert report["exact_duplicates_count"] == 1
    assert report["exact_duplicates"][0]["dropped_question_id"] == "CYBER-A-0002"

def test_near_duplicate_jaccard_detection():
    """Verify near-duplicate questions above Jaccard threshold are flagged."""
    engine = DeduplicationEngine(jaccard_threshold=0.60)
    item1 = {"question_id": "CYBER-A-0001", "question": "What is the standard IANA default port for SSH over TCP?"}
    item2 = {"question_id": "CYBER-A-0002", "question": "What is the standard IANA default port for SSH over TCP connection?"}
    
    clean, report = engine.process_items([item1, item2])
    assert len(clean) == 1
    assert report["near_duplicates_count"] == 1
    assert report["near_duplicates"][0]["question_id_2"] == "CYBER-A-0002"
