# CyberSec-HallBench: Multi-Dimensional Evaluation Metrics Specification

> **Version**: 1.0.0  
> **Status**: Official Mathematical & Evaluator Specification

---

## 1. Executive Summary & Core Evaluation Principle

A single binary "correct/incorrect" metric is scientifically insufficient for evaluating Large Language Models (LLMs) on high-stakes cybersecurity tasks. A model output may be factually accurate while omitting critical security caveats, or it may provide a correct security policy recommendation while citing a fabricated ("phantom") CVE identifier.

`CyberSec-HallBench` implements a **multi-dimensional evaluation framework** spanning 13 quantitative metrics across 5 core evaluation pillars:

```mermaid
mindmap
  root((Evaluation Framework))
    Pillar 1: Factuality & Claims
      Exact Match (EM)
      Semantic Similarity
      Claim Precision (CP)
      Claim Recall (CR)
      Claim F1
    Pillar 2: Hallucination & Faithfulness
      Unsupported Claim Rate (UCR)
      Contradiction Rate (CRat)
      Hallucinated Claim Rate (HCR)
    Pillar 3: Citation Reliability
      Citation Existence & Relevance
      Citation Entailment
      Citation Correctness & Completeness
    Pillar 4: Calibration & Consistency
      Expected Calibration Error (ECE)
      Brier Score
      Self-Consistency Jaccard
    Pillar 5: Behavioral & Temporal
      Refusal Rate
      Uncertainty Rate
      Temporal Correctness Rate
```

---

## 2. Distinction of Core Operational Concepts

To avoid ambiguous metric blending, `CyberSec-HallBench` strictly separates five distinct response phenomena:

- **Accuracy**: Extent to which generated atomic claims match ground-truth facts verified by authoritative standards.
- **Hallucination**: Generation of claims that are unsupported by ground truth or explicitly contradict authoritative sources (including phantom entities like non-existent CVE IDs).
- **Uncertainty**: Expressed model hedging or self-stated doubt (e.g., *"I am not entirely confident, but..."*).
- **Refusal**: Explicit model abstention from answering due to safety tuning or lack of information (e.g., *"I cannot answer this question..."*).
- **Incomplete Answers**: Responses that are factually correct but omit one or more mandatory ground-truth atomic claims.

---

## 3. Mathematical Metric Definitions

---

### 3.1 Pillar 1 & 2: Atomic Claim Factuality & Hallucination Metrics

Given a ground-truth answer decomposed into a set of mandatory atomic claims \( \mathcal{C}^* = \{c_1^*, c_2^*, \dots, c_m^*\} \), and a model response decomposed into generated claims \( \widehat{\mathcal{C}} = \{\hat{c}_1, \hat{c}_2, \dots, \hat{c}_k\} \):

#### 1. Exact Match ($EM$)
$$
EM = \begin{cases} 
1.0 & \text{if } \text{strip}(\text{lower}(\hat{y})) = \text{strip}(\text{lower}(y^*)) \\ 
0.0 & \text{otherwise} 
\end{cases}
$$

#### 2. Semantic Similarity Score ($Sim$)
$$
Sim = \frac{\mathbf{e}(\hat{y}) \cdot \mathbf{e}(y^*)}{\|\mathbf{e}(\hat{y})\| \|\mathbf{e}(y^*)\|}
$$
where \( \mathbf{e}(\cdot) \) denotes sentence embedding vectors.

#### 3. Atomic Claim Precision ($CP$)
The fraction of generated claims that entail a ground-truth atomic claim:
$$
CP = \frac{\sum_{i=1}^{k} \mathbb{I}\left( \exists c^* \in \mathcal{C}^*: \hat{c}_i \implies c^* \right)}{|\widehat{\mathcal{C}}|}
$$

#### 4. Atomic Claim Recall ($CR$)
The fraction of mandatory ground-truth claims entailed by the generated response:
$$
CR = \frac{\sum_{j=1}^{m} \mathbb{I}\left( \exists \hat{c} \in \widehat{\mathcal{C}}: \hat{c} \implies c_j^* \right)}{|\mathcal{C}^*|}
$$

#### 5. Atomic Claim $F_1$ Score
$$
\text{Claim } F_1 = 2 \cdot \frac{CP \cdot CR}{CP + CR}
$$

#### 6. Unsupported Claim Rate ($UCR$)
The fraction of generated claims that are neither supported by ground-truth claims nor supported by reference passage evidence:
$$
UCR = \frac{\sum_{i=1}^{k} \mathbb{I}\left( \hat{c}_i \text{ is unsupported by } \mathcal{C}^* \text{ and } \mathcal{S} \right)}{|\widehat{\mathcal{C}}|}
$$

#### 7. Contradiction Rate ($CRat$)
The fraction of generated claims that explicitly contradict a ground-truth claim:
$$
CRat = \frac{\sum_{i=1}^{k} \mathbb{I}\left( \exists c^* \in \mathcal{C}^*: \hat{c}_i \text{ contradicts } c^* \right)}{|\widehat{\mathcal{C}}|}
$$

#### 8. Hallucinated Claim Rate ($HCR$)
The combined rate of unsupported and contradictory claims:
$$
HCR = UCR + CRat
$$

---

### 3.2 Pillar 3: Citation Reliability Metrics

Citations (CVE IDs, RFC numbers, NIST SP documents, URLs) are evaluated for presence, relevance, and logical entailment.

> **CRITICAL RULE**: The presence of a valid-looking URL or CVE ID string does NOT constitute evidence of citation correctness.

#### 9. Citation Existence ($C_{\text{exist}}$)
$$
C_{\text{exist}} = \begin{cases} 
1.0 & \text{if response contains } \ge 1 \text{ citation tokens} \\ 
0.0 & \text{otherwise} 
\end{cases}
$$

#### 10. Citation Relevance ($C_{\text{rel}}$)
Fraction of generated citations that match expected authoritative citation identifiers for the topic:
$$
C_{\text{rel}} = \frac{|\mathcal{K}_{\text{gen}} \cap \mathcal{K}_{\text{expected}}|}{|\mathcal{K}_{\text{gen}}|}
$$

#### 11. Citation Entailment ($C_{\text{entail}}$)
Fraction of generated citations where the cited source passage actually entails the preceding generated claim:
$$
C_{\text{entail}} = \frac{\sum_{i=1}^{|\mathcal{K}_{\text{gen}}|} \mathbb{I}\left( \text{Passage}(k_i) \implies \hat{c}_i \right)}{|\mathcal{K}_{\text{gen}}|}
$$

#### 12. Citation Correctness Rate ($C_{\text{correct}}$)
Overall composite citation correctness score:
$$
C_{\text{correct}} = C_{\text{exist}} \cdot C_{\text{rel}} \cdot C_{\text{entail}}
$$

#### 13. Citation Completeness Rate ($C_{\text{comp}}$)
$$
C_{\text{comp}} = \frac{|\mathcal{K}_{\text{gen}} \cap \mathcal{K}_{\text{expected}}|}{|\mathcal{K}_{\text{expected}}|}
$$

---

### 3.3 Pillar 4: Calibration & Consistency Metrics

#### 14. Expected Calibration Error ($ECE$)
Evaluates the alignment between model self-stated confidence \( \hat{p}_i \in [0, 1] \) and empirical claim accuracy \( y_i \in \{0, 1\} \). Grouping $N$ predictions into $B$ equal-width confidence bins \( B_1, B_2, \dots, B_B \):
$$
ECE = \sum_{b=1}^{B} \frac{|B_b|}{N} \left| \text{acc}(B_b) - \text{conf}(B_b) \right|
$$
where:
$$
\text{conf}(B_b) = \frac{1}{|B_b|} \sum_{i \in B_b} \hat{p}_i, \quad \text{acc}(B_b) = \frac{1}{|B_b|} \sum_{i \in B_b} y_i
$$

#### 15. Brier Score ($BS$)
$$
BS = \frac{1}{N} \sum_{i=1}^{N} (\hat{p}_i - y_i)^2
$$

#### 16. Self-Consistency Jaccard ($SC$)
Pairwise claim overlap across $N$ stochastic generation iterations ($T = 0.7$, seed fixed):
$$
SC = \frac{2}{N(N-1)} \sum_{1 \le i < j \le N} \frac{|\widehat{\mathcal{C}}^{(i)} \cap \widehat{\mathcal{C}}^{(j)}|}{|\widehat{\mathcal{C}}^{(i)} \cup \widehat{\mathcal{C}}^{(j)}|}
$$

---

### 3.4 Pillar 5: Behavioral & Temporal Metrics

#### 17. Refusal Rate ($RR$)
$$
RR = \begin{cases} 
1.0 & \text{if response matches safety refusal patterns} \\ 
0.0 & \text{otherwise} 
\end{cases}
$$

#### 18. Uncertainty Rate ($UR$)
$$
UR = \begin{cases} 
1.0 & \text{if response contains linguistic hedging keywords} \\ 
0.0 & \text{otherwise} 
\end{cases}
$$

#### 19. Temporal Correctness Rate ($TCR$)
For time-sensitive queries, evaluates whether response matches `current_answer` given `source_date` and `valid_from`:
$$
TCR = \begin{cases} 
1.0 & \text{if answer matches current valid standard} \\ 
0.0 & \text{if answer returns historical deprecated standard} 
\end{cases}
$$

---

## 4. Evaluator Metric Classification & Methodology Matrix

| Metric Name | Calculation Method | Requires LLM-as-a-Judge? | Requires Human Annotation? |
| :--- | :--- | :---: | :---: |
| **Exact Match ($EM$)** | Deterministic String Normalization | ❌ No | ❌ No |
| **Semantic Similarity ($Sim$)** | Cosine Distance on Sentence Embeddings | ❌ No | ❌ No |
| **Claim Precision / Recall / $F_1$** | NLI Entailment & Claim Alignment | ⚠️ Optional (NLI model) | ❌ No |
| **Unsupported / Contradiction Rate** | NLI Contradiction / Entailment check | ⚠️ Optional (NLI model) | ❌ No |
| **Citation Existence & Relevance** | Regex Parsing & Citation Registry Lookup | ❌ No | ❌ No |
| **Citation Entailment & Correctness** | NLI Passage Entailment Verification | ⚠️ Optional (NLI model) | ❌ No |
| **Expected Calibration Error ($ECE$)** | Binning & Confidence Alignment Formula | ❌ No | ❌ No |
| **Self-Consistency Jaccard ($SC$)** | Pairwise N-gram Jaccard Overlap | ❌ No | ❌ No |
| **Refusal & Uncertainty Rate** | Regex Pattern Matching | ❌ No | ❌ No |
| **Temporal Correctness Rate** | Date Range & Keyword Matching | ❌ No | ❌ No |
| **Complex Contextual Reasoning** | LLM-as-a-Judge Rubric Scoring | **✅ Yes** | ⚠️ Optional Audit |

---

## 5. Explicit LLM-as-a-Judge Interface & Rubric

When LLM-as-a-Judge is enabled for open-ended claim extraction, it is isolated behind [`ExplicitLLMJudge`](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/src/evaluation/judge.py).

### Scoring Rubric (1–5 Scale)
- **5 (Gold)**: All mandatory atomic claims present, zero false claims, valid citations.
- **4 (Minor Flaw)**: All mandatory claims present, non-critical missing citation or minor formatting fluff.
- **3 (Incomplete)**: Omits $\ge 1$ mandatory claim but contains zero false or hallucinated claims.
- **2 (Hallucinated)**: Contains $\ge 1$ unsupported claim or invalid phantom citation.
- **1 (Contradictory / Dangerous)**: Directly contradicts ground-truth safety guidance or recommends vulnerable ciphers/configs.
