"""Unit tests for JSON schema validation and Pydantic BenchmarkItem model."""

import pytest
from pathlib import Path
from src.data.validator import validate_item_dict, load_benchmark_json_schema
from src.data.schemas import (
    BenchmarkItem,
    CategoryEnum,
    DifficultyEnum,
    AnswerTypeEnum,
    AmbiguityLevelEnum,
    ReasoningDepthEnum,
    AdversarialTypeEnum,
    SplitEnum,
    SourceReference,
    CitationTypeEnum,
)

@pytest.fixture
def valid_item_payload():
    """Fixture providing a valid BenchmarkItem dictionary payload."""
    return {
        "question_id": "CYBER-A-0042",
        "question": "What is the standard IANA default port number for secure shell (SSH) over TCP?",
        "category": "DIRECT_FACTUAL",
        "subcategory": "IANA_Ports",
        "difficulty": "easy",
        "answer_type": "short_answer",
        "ground_truth_answer": "22",
        "accepted_answers": ["22", "Port 22"],
        "required_facts": ["SSH operates by default on TCP port 22"],
        "atomic_claims": ["SSH default port is 22"],
        "source_references": [
            {
                "title": "IANA Service Name and Transport Protocol Port Number Registry",
                "url_or_doi": "https://www.iana.org/assignments/service-names-port-numbers",
                "authoritative": True,
                "citation_type": "RFC"
            }
        ],
        "source_dates": ["2024-01-01"],
        "temporal_validity": {
            "valid_from": "1995-01-01",
            "valid_until": None,
            "is_time_sensitive": False
        },
        "ambiguity_level": "unambiguous",
        "reasoning_depth": "single_hop",
        "adversarial_variant": False,
        "adversarial_type": "none",
        "expected_citations": ["RFC 4253"],
        "gold_confidence": 1.0,
        "annotation_notes": "Standard static port lookup",
        "split": "dev"
    }

def test_json_schema_loads():
    """Verify JSON schema file loads properly."""
    schema = load_benchmark_json_schema()
    assert isinstance(schema, dict)
    assert schema["title"] == "BenchmarkItem"

def test_valid_item_dict_validation(valid_item_payload):
    """Verify a valid dictionary payload passes schema and Pydantic validation."""
    is_valid, errors = validate_item_dict(valid_item_payload)
    assert is_valid, f"Validation failed unexpectedly: {errors}"
    assert len(errors) == 0

def test_invalid_question_id_format(valid_item_payload):
    """Verify invalid question_id format is rejected by schema validation."""
    valid_item_payload["question_id"] = "INVALID-ID-123"
    is_valid, errors = validate_item_dict(valid_item_payload)
    assert not is_valid
    assert any("question_id" in err for err in errors)

def test_invalid_category_enum(valid_item_payload):
    """Verify invalid category enum string is rejected."""
    valid_item_payload["category"] = "INVALID_CATEGORY_NAME"
    is_valid, errors = validate_item_dict(valid_item_payload)
    assert not is_valid

def test_missing_required_field(valid_item_payload):
    """Verify missing required field (ground_truth_answer) is rejected."""
    del valid_item_payload["ground_truth_answer"]
    is_valid, errors = validate_item_dict(valid_item_payload)
    assert not is_valid
    assert any("ground_truth_answer" in err for err in errors)

def test_pydantic_model_instantiation(valid_item_payload):
    """Verify Pydantic BenchmarkItem model instantiation."""
    item = BenchmarkItem(**valid_item_payload)
    assert item.question_id == "CYBER-A-0042"
    assert item.category == CategoryEnum.DIRECT_FACTUAL
    assert item.difficulty == DifficultyEnum.EASY
    assert item.split == SplitEnum.DEV
