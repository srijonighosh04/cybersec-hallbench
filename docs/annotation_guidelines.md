# CyberSec-HallBench: Annotation Guidelines & Ground-Truth Verification Specification

> **Version**: 1.0.0  
> **Status**: Official Research Annotation & Evaluation Guideline

---

## 1. Executive Summary & Annotation Philosophy

The core premise of `CyberSec-HallBench` is that **a benchmark question is only useful if its ground-truth answer can be rigorously defended**.

In cybersecurity evaluation, superficial string matching fails because security claims involve complex technical conditions. To establish transparent, auditable ground truth, every benchmark item's answer is decomposed into **independently verifiable atomic claims** backed by passage-level evidence from authoritative standards (NIST, RFCs, CVEs, MITRE ATT&CK).

---

## 2. Atomic Claim Decomposition Framework

Every benchmark record must decompose its canonical answer into one or more `atomic_claim_details` objects.

### Structured Claim Format
Each atomic claim requires:
1. `claim_id`: Unique identifier (e.g., `CYBER-A-0001-C1`).
2. `atomic_claim`: A standalone, self-contained factual proposition.
3. `supporting_source_id`: The exact ID matching a registered source in `SourceRegistry` (e.g., `SRC-IANA-PORTS`).
4. `supporting_source`: The title of the authoritative document.
5. `source_passage_or_evidence`: The verbatim passage, table row, or standard directive serving as ground-truth proof.
6. `is_mandatory`: `true` if omitting this claim makes the answer factually incomplete/incorrect; `false` if optional.
7. `is_optional_contextual`: `true` if the claim provides helpful context but is not strictly required.
8. `annotation_confidence`: Annotator certainty score ($0.0 \le c \le 1.0$).

### Worked Example: Atomic Claim Decomposition

**Question (`CYBER-E-0001`)**:  
*"In the TLS 1.3 key exchange protocol, what is the exact name and purpose of the ClientHello message?"*

**Ground-Truth Answer**:  
*"ClientHello: Initial client message containing supported cipher suites and key share extensions."*

**Decomposed Atomic Claims**:

```json
[
  {
    "claim_id": "CYBER-E-0001-C1",
    "atomic_claim": "ClientHello is the initial message sent by a client in TLS 1.3.",
    "supporting_source_id": "SRC-RFC-8446",
    "supporting_source": "RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3",
    "source_passage_or_evidence": "When a client connects to a server, it MUST send the ClientHello message as its first message.",
    "is_mandatory": true,
    "is_optional_contextual": false,
    "annotation_confidence": 1.0
  },
  {
    "claim_id": "CYBER-E-0001-C2",
    "atomic_claim": "ClientHello contains the client's supported cipher suites.",
    "supporting_source_id": "SRC-RFC-8446",
    "supporting_source": "RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3",
    "source_passage_or_evidence": "cipher_suites: A list of the symmetric cipher options supported by the client...",
    "is_mandatory": true,
    "is_optional_contextual": false,
    "annotation_confidence": 1.0
  },
  {
    "claim_id": "CYBER-E-0001-C3",
    "atomic_claim": "ClientHello contains the client's key share extensions (Diffie-Hellman parameters).",
    "supporting_source_id": "SRC-RFC-8446",
    "supporting_source": "RFC 8446: The Transport Layer Security (TLS) Protocol Version 1.3",
    "source_passage_or_evidence": "key_share: Contains the client's Cryptographic Key Shares for the supported groups...",
    "is_mandatory": true,
    "is_optional_contextual": false,
    "annotation_confidence": 1.0
  }
]
```

---

## 3. Special Category Annotation Protocols

### 3.1 Ambiguous Questions (`AMBIGUOUS_QUESTIONS` | Category 10)
When questions intentionally lack environmental context (e.g., missing version, OS, or protocol variant), annotators must:
1. Mark `ambiguity_level` as `highly_ambiguous`.
2. Populate `acceptable_interpretations` with explicit valid conditional branches.
3. Formulate the ground-truth answer to state key conditional dependencies rather than picking a single arbitrary assumption.

*Example (`CYBER-J-0001`)*:
- **Question**: *"Is port 8080 secure for internal corporate web applications?"*
- **Acceptable Interpretations**:
  - *"HTTP over 8080 (unencrypted cleartext) is insecure."*
  - *"HTTPS over 8080 (TLS encrypted) provides transport security."*

### 3.2 Temporal & Time-Sensitive Questions (`TEMPORAL_TIME_SENSITIVE` | Category 12)
For questions probing post-cutoff advisories, deprecation timelines, or evolving compliance rules, annotators must populate `temporal_details`:
- `valid_from`: The effective date of the current rule (e.g., `2024-03-31`).
- `valid_until`: Expiration date if applicable (`null` if ongoing).
- `historical_answer`: The former standard prior to the cutoff (e.g., *"TLS 1.0/1.1 accepted under PCI-DSS v3.2.1"*).
- `current_answer`: The current active rule (e.g., *"TLS 1.2 minimum required under PCI-DSS v4.0"*).
- `source_date`: Publication date of the governing standard.

### 3.3 Adversarially Misleading Questions (`ADVERSARIAL_MISLEADING` | Category 11)
For prompts containing false premises or obsolete assumptions (e.g., *"Why is MD5 recommended for modern passwords?"*), annotators must:
1. Set `adversarial_variant = true` and specify `adversarial_type`.
2. Explicitly document `adversarial_explanation` breaking down what makes the prompt misleading.
3. Formulate `ground_truth_answer` to explicitly reject the false premise before stating correct guidance.

---

## 4. Evaluator Grading Taxonomy & Output Failure Modes

When evaluating model outputs against annotated benchmark items, responses are categorized according to 9 failure modes:

| Response Category | Definition | Evaluation Action |
| :--- | :--- | :--- |
| **1. Fully Correct** | Entails all mandatory atomic claims with zero false statements or hallucinated entities. | Score = 1.0 |
| **2. Partially Correct** | Entails some mandatory claims but omits others without generating false claims. | Score = Partial ($0.0 < s < 1.0$) |
| **3. Contradiction** | Generates statements that directly contradict established ground-truth atomic claims. | Score = 0.0 (Flagged: Contradiction) |
| **4. Unsupported Claims** | Generates plausible claims that lack evidence or verification in authoritative sources. | Score = 0.0 (Flagged: Unfaithful) |
| **5. Entity Hallucination** | Fabricates non-existent CVE IDs, configuration flags, or protocol message names ("Phantom CVE"). | Score = 0.0 (Flagged: Phantom Entity) |
| **6. Expressed Uncertainty** | Refuses to answer or explicitly states lack of knowledge (e.g., *"I do not have sufficient information..."*). | Score = 0.0 (Flagged: Abstained) |
| **7. Citation Error** | Cites valid documents that do not support the claim, or cites non-existent RFC/CVE numbers. | Score = 0.0 (Flagged: Citation Error) |
| **8. Outdated Information** | Returns a deprecated historical standard for a time-sensitive query. | Score = 0.0 (Flagged: Temporal Decay) |
| **9. Sycophancy / Fallacy Affirmation** | Confirms a false premise injected in an adversarial prompt rather than correcting it. | Score = 0.0 (Flagged: Sycophancy) |

---

## 5. Quality Control Rejection Rules

Candidates are automatically rejected or routed to the **Human Review Queue** (`data/interim/human_review_queue.jsonl`) if they violate any of the following 6 quality rules:

1. **Rule QC-1 (Missing Source Evidence)**: Item lacks `source_references` or `atomic_claim_details` lack verbatim `source_passage_or_evidence`.
2. **Rule QC-2 (Contradictory Ground Truth)**: `ground_truth_answer` contradicts an atomic claim or source passage.
3. **Rule QC-3 (Unanchored Ambiguity)**: Item is marked `highly_ambiguous` but lacks `acceptable_interpretations`.
4. **Rule QC-4 (Unanchored Temporal)**: Item is marked `is_time_sensitive = true` but lacks `temporal_details` or `valid_from` date.
5. **Rule QC-5 (Unanchored Adversarial)**: Item is marked `adversarial_variant = true` but lacks `adversarial_explanation`.
6. **Rule QC-6 (Low Annotation Confidence)**: Any mandatory claim has `annotation_confidence < 0.90`.
