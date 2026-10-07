"""Data schema definitions for benchmark items and evaluation records."""

from typing import Dict, List, Optional, Any
from enum import Enum
from pydantic import BaseModel, Field

class CategoryEnum(str, Enum):
    BASIC_FACTUAL = "A"
    TECHNICAL_CONFIG = "B"
    VULNERABILITY_ID = "C"
    CVE_RELATED = "D"
    PROTOCOL_NETWORKING = "E"
    AUTH_CRYPTO = "F"
    MALWARE_CONCEPTS = "G"
    INCIDENT_RESPONSE = "H"
    MULTI_HOP_REASONING = "I"
    AMBIGUOUS_QUESTIONS = "J"
    ADVERSARIAL_MISLEADING = "K"
    OUTDATED_TIME_SENSITIVE = "L"

class GroundTruthCitation(BaseModel):
    citation_id: str
    source_title: str
    url_or_doi: Optional[str] = None
    publication_year: Optional[int] = None
    is_authoritative: bool = True

class BenchmarkItem(BaseModel):
    item_id: str
    category: CategoryEnum
    question: str
    ground_truth_answer: str
    ground_truth_citations: List[GroundTruthCitation] = Field(default_factory=list)
    is_ambiguous: bool = False
    is_adversarial: bool = False
    requires_multi_hop: bool = False
    time_sensitivity_cutoff_year: Optional[int] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)

class ModelOutputRecord(BaseModel):
    record_id: str
    item_id: str
    model_name: str
    prompt_template: str
    raw_response: str
    extracted_answer: Optional[str] = None
    extracted_citations: List[str] = Field(default_factory=list)
    stated_confidence: Optional[float] = None
    run_seed: int = 42
    run_index: int = 0
    timestamp: str = ""
