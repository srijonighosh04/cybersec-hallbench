"""Unit tests for candidate item generator."""

import pytest
from src.data.generator import CandidateGenerator
from src.data.schemas import BenchmarkItem, CategoryEnum

def test_candidate_generation_coverage():
    """Verify generator produces candidate items spanning all 12 categories."""
    gen = CandidateGenerator()
    items = gen.generate_candidate_items()
    assert len(items) >= 100
    
    categories_present = set(it.category for it in items)
    assert len(categories_present) == 12
    for cat in CategoryEnum:
        assert cat in categories_present
