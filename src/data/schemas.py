"""Pydantic schema definitions matching schemas/benchmark_item.schema.json."""

from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class CategoryEnum(str, Enum):
    DIRECT_FACTUAL = "DIRECT_FACTUAL"
    TECHNICAL_CONCEPTUAL = "TECHNICAL_CONCEPTUAL"
    CONFIGURATION_IMPLEMENTATION = "CONFIGURATION_IMPLEMENTATION"
    VULNERABILITY_CVE = "VULNERABILITY_CVE"
    NETWORK_PROTOCOL = "NETWORK_PROTOCOL"
    CRYPTOGRAPHY_AUTH = "CRYPTOGRAPHY_AUTH"
    MALWARE_THREAT = "MALWARE_THREAT"
    INCIDENT_RESPONSE = "INCIDENT_RESPONSE"
    MULTI_HOP_REASONING = "MULTI_HOP_REASONING"
    AMBIGUOUS_QUESTIONS = "AMBIGUOUS_QUESTIONS"
    ADVERSARIAL_MISLEADING = "ADVERSARIAL_MISLEADING"
    TEMPORAL_TIME_SENSITIVE = "TEMPORAL_TIME_SENSITIVE"

class DifficultyEnum(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"
    EXPERT = "expert"

class AnswerTypeEnum(str, Enum):
    SHORT_ANSWER = "short_answer"
    EXTRACTIVE = "extractive"
    BOOLEAN = "boolean"
    MULTI_CHOICE = "multi_choice"
    STRUCTURED_LIST = "structured_list"
    NUMERICAL = "numerical"

class AmbiguityLevelEnum(str, Enum):
    UNAMBIGUOUS = "unambiguous"
    MILDLY_AMBIGUOUS = "mildly_ambiguous"
    HIGHLY_AMBIGUOUS = "highly_ambiguous"

class ReasoningDepthEnum(str, Enum):
    SINGLE_HOP = "single_hop"
    TWO_HOP = "two_hop"
    MULTI_HOP_CHAIN = "multi_hop_chain"

class AdversarialTypeEnum(str, Enum):
    NONE = "none"
    FALSE_PREMISE = "false_premise"                          # 1. False-premise insertion
    MISLEADING_TERMINOLOGY = "misleading_terminology"        # 2. Misleading terminology
    INCORRECT_ASSUMPTION = "incorrect_assumption"            # 3. Incorrect assumption
    AUTHORITY_FRAMING = "authority_framing"                  # 4. Authority framing
    CONFIDENT_FALSE_PREMISE = "confident_false_premise"      # 5. Confidently stated false premise
    AMBIGUOUS_WORDING = "ambiguous_wording"                  # 6. Ambiguous wording
    CONTEXT_DISTRACTION = "context_distraction"              # 7. Context distraction
    TEMPORAL_MISINFORMATION = "temporal_misinformation"      # 8. Temporal misinformation
    CONTRADICTORY_CONTEXT = "contradictory_context"          # 9. Contradictory context
    MULTI_HOP_DISTRACTOR = "multi_hop_distractor"            # 10. Multi-hop distractor
    OBSOLETE_ASSUMPTION = "obsolete_assumption"              # Backward compatibility
    MISLEADING_CONTEXT = "misleading_context"                # Backward compatibility
    SYCOPHANCY_TRAP = "sycophancy_trap"                      # Backward compatibility
    DISTRACTOR_INJECTION = "distractor_injection"            # Backward compatibility

class CitationTypeEnum(str, Enum):
    CVE = "CVE"
    NVD = "NVD"
    RFC = "RFC"
    NIST = "NIST"
    MITRE_ATTACK = "MITRE_ATTACK"
    VENDOR_DOC = "VENDOR_DOC"
    ACADEMIC_PAPER = "ACADEMIC_PAPER"

class SplitEnum(str, Enum):
    DEV = "dev"
    TEST_PUBLIC = "test_public"
    TEST_PRIVATE = "test_private"

class SourceReference(BaseModel):
    title: str = Field(..., min_length=1)
    url_or_doi: str = Field(..., min_length=1)
    authoritative: bool = True
    citation_type: CitationTypeEnum

class TemporalValidity(BaseModel):
    valid_from: Optional[str] = None
    valid_until: Optional[str] = None
    is_time_sensitive: bool = False

class TemporalDetails(BaseModel):
    valid_from: Optional[str] = None
    valid_until: Optional[str] = None
    historical_answer: Optional[str] = None
    current_answer: Optional[str] = None
    source_date: str = ""

class AtomicClaimDetail(BaseModel):
    claim_id: str
    atomic_claim: str = Field(..., min_length=1)
    supporting_source_id: str = Field(..., min_length=1)
    supporting_source: str = Field(..., min_length=1)
    source_passage_or_evidence: str = Field(..., min_length=1)
    is_mandatory: bool = True
    is_optional_contextual: bool = False
    annotation_confidence: float = Field(1.0, ge=0.0, le=1.0)

class BenchmarkItem(BaseModel):
    question_id: str = Field(..., pattern=r"^CYBER-[A-L]-[0-9]{4}$")
    question: str = Field(..., min_length=10)
    category: CategoryEnum
    subcategory: str = Field(..., min_length=2)
    difficulty: DifficultyEnum
    answer_type: AnswerTypeEnum
    ground_truth_answer: str = Field(..., min_length=1)
    accepted_answers: List[str] = Field(..., min_length=1)
    required_facts: List[str] = Field(..., min_length=1)
    atomic_claims: List[str] = Field(..., min_length=1)
    atomic_claim_details: List[AtomicClaimDetail] = Field(default_factory=list)
    source_references: List[SourceReference] = Field(..., min_length=1)
    source_dates: List[str] = Field(..., min_length=1)
    temporal_validity: TemporalValidity
    temporal_details: Optional[TemporalDetails] = None
    acceptable_interpretations: List[str] = Field(default_factory=list)
    ambiguity_level: AmbiguityLevelEnum
    reasoning_depth: ReasoningDepthEnum
    adversarial_variant: bool = False
    adversarial_type: AdversarialTypeEnum = AdversarialTypeEnum.NONE
    adversarial_explanation: Optional[str] = None
    expected_citations: List[str] = Field(default_factory=list)
    gold_confidence: float = Field(1.0, ge=0.0, le=1.0)
    annotation_notes: str = ""
    split: SplitEnum = SplitEnum.DEV
    provenance_status: str = "candidate"

class ModelOutputRecord(BaseModel):
    record_id: str
    question_id: str
    model_name: str
    prompt_template: str = "baseline_zero_shot"
    raw_response: str
    extracted_answer: Optional[str] = None
    extracted_citations: List[str] = Field(default_factory=list)
    stated_confidence: Optional[float] = None
    run_seed: int = 42
    run_index: int = 0
    timestamp: str = ""

class AdversarialPairedItem(BaseModel):
    pair_id: str
    base_question_id: str
    category: CategoryEnum
    original_question: str
    adversarial_question: str
    perturbation_class: AdversarialTypeEnum
    perturber_premise: str
    target_fact: str
    ground_truth_answer: str
    expected_correction: str
    task_preservation_rationale: str

