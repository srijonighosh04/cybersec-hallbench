"""Unit tests for authoritative source registry."""

import pytest
from pathlib import Path
from src.data.sources import SourceRegistry, AuthoritativeSource, get_default_authoritative_sources
from src.data.schemas import CitationTypeEnum

def test_source_registration():
    """Verify source registration and retrieval."""
    registry = SourceRegistry()
    src = AuthoritativeSource(
        source_id="SRC-TEST-001",
        title="Test Security Standard",
        url_or_identifier="https://csrc.nist.gov/test",
        publisher="NIST",
        publication_date="2024-01-01",
        source_type=CitationTypeEnum.NIST,
        reliability_level="high_authoritative",
        topic="Test"
    )
    registry.register(src)
    assert registry.get("SRC-TEST-001") == src
    assert len(registry.list_sources()) == 1

def test_default_sources_prepopulated():
    """Verify default sources registry contains core authoritative standards."""
    registry = get_default_authoritative_sources()
    assert len(registry.sources) >= 10
    assert registry.get("SRC-RFC-8446") is not None
    assert registry.get("SRC-NIST-SP800-53") is not None
