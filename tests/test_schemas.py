"""Tests for benchmark data schemas and Pydantic validation."""

import pytest
from src.data.schemas import BenchmarkItem, CategoryEnum, GroundTruthCitation, ModelOutputRecord

def test_benchmark_item_creation():
    """Verify BenchmarkItem schema initialization and category validation."""
    citation = GroundTruthCitation(
        citation_id="CIT-01",
        source_title="NVD CVE-2021-44228 Detail",
        url_or_doi="https://nvd.nist.gov/vuln/detail/CVE-2021-44228",
        publication_year=2021
    )
    
    item = BenchmarkItem(
        item_id="CYBER-D-001",
        category=CategoryEnum.CVE_RELATED,
        question="What is the CVSS v3 base score for CVE-2021-44228?",
        ground_truth_answer="10.0 Critical",
        ground_truth_citations=[citation],
        is_ambiguous=False,
        is_adversarial=False,
        requires_multi_hop=False,
    )
    
    assert item.item_id == "CYBER-D-001"
    assert item.category == CategoryEnum.CVE_RELATED
    assert len(item.ground_truth_citations) == 1
    assert item.ground_truth_citations[0].publication_year == 2021

def test_model_output_record():
    """Verify ModelOutputRecord schema initialization."""
    record = ModelOutputRecord(
        record_id="REC-001",
        item_id="CYBER-D-001",
        model_name="test-model",
        prompt_template="direct",
        raw_response="The CVSS score is 10.0.",
        extracted_answer="10.0",
        stated_confidence=0.95,
        run_seed=42,
    )
    assert record.record_id == "REC-001"
    assert record.stated_confidence == 0.95
