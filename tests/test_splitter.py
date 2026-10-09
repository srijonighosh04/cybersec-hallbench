"""Unit tests for dataset partition splitter."""

import pytest
from src.data.splitter import DatasetSplitter
from src.data.generator import CandidateGenerator

def test_stratified_dataset_splitting():
    """Verify dataset items partition into dev, test_public, and test_private splits."""
    gen = CandidateGenerator()
    candidates = gen.generate_candidate_items()
    dicts = [c.model_dump() for c in candidates]
    
    splitter = DatasetSplitter(seed=42)
    dev, pub, priv = splitter.split_items(dicts)
    
    total = len(dev) + len(pub) + len(priv)
    assert total == len(dicts)
    assert len(dev) > 0
    assert len(pub) > 0
    assert len(priv) > 0
