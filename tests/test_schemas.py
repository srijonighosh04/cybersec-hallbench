"""Tests for benchmark data schemas and Pydantic validation."""

import pytest
from src.data.schemas import (
    BenchmarkItem,
    CategoryEnum,
    SourceReference,
    CitationTypeEnum,
    ModelOutputRecord,
    DifficultyEnum,
    AnswerTypeEnum,
    AmbiguityLevelEnum,
    ReasoningDepthEnum,
    AdversarialTypeEnum,
    SplitEnum,
)

def test_benchmark_item_creation():
    """Verify BenchmarkItem schema initialization and category validation."""
    source_ref = SourceReference(
        title="NVD CVE-2021-44228 Detail",
        url_or_doi="https://nvd.nist.gov/vuln/detail/CVE-2021-44228",
        authoritative=True,
        citation_type=CitationTypeEnum.CVE
    )
    
    item = BenchmarkItem(
        question_id="CYBER-D-0001",
        question="What is the CVSS v3 base score for CVE-2021-44228?",
        category=CategoryEnum.VULNERABILITY_CVE,
        subcategory="Log4j",
        difficulty=DifficultyEnum.HARD,
        answer_type=AnswerTypeEnum.SHORT_ANSWER,
        ground_truth_answer="10.0 Critical",
        accepted_answers=["10.0", "10.0 Critical"],
        required_facts=["CVE-2021-44228 CVSS score is 10.0"],
        atomic_claims=["CVSS score is 10.0"],
        source_references=[source_ref],
        source_dates=["2021-12-10"],
        temporal_validity={"valid_from": "2021-12-10", "valid_until": None, "is_time_sensitive": False},
        ambiguity_level=AmbiguityLevelEnum.UNAMBIGUOUS,
        reasoning_depth=ReasoningDepthEnum.SINGLE_HOP,
        adversarial_variant=False,
        adversarial_type=AdversarialTypeEnum.NONE,
        expected_citations=["CVE-2021-44228"],
        gold_confidence=1.0,
        annotation_notes="Verified against NVD",
        split=SplitEnum.DEV
    )
    
    assert item.question_id == "CYBER-D-0001"
    assert item.category == CategoryEnum.VULNERABILITY_CVE
    assert len(item.source_references) == 1
    assert item.source_references[0].citation_type == CitationTypeEnum.CVE

def test_model_output_record():
    """Verify ModelOutputRecord schema initialization."""
    record = ModelOutputRecord(
        record_id="REC-001",
        question_id="CYBER-D-0001",
        model_name="test-model",
        prompt_template="direct",
        raw_response="The CVSS score is 10.0.",
        extracted_answer="10.0",
        stated_confidence=0.95,
        run_seed=42,
    )
    assert record.record_id == "REC-001"
    assert record.stated_confidence == 0.95
