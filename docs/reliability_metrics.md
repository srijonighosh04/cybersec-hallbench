# Secondary Reliability Analysis Methodology: CyberSec-HallBench

## 1. Executive Summary & Purpose

Evaluating Large Language Models (LLMs) on factual accuracy alone provides an incomplete assessment of their operational fitness for cybersecurity. A model that achieves 70% accuracy is dangerous if it asserts its incorrect 30% with unwavering 99% confidence. Similarly, a model whose answers oscillate randomly across repetitions cannot be trusted in incident response playbooks, and a model that invents non-existent RFCs or CVEs creates hazardous security vulnerabilities.

This document formalizes the methodology, mathematical formulations, and evaluation protocols for the **Three Secondary Reliability Dimensions** of **CyberSec-HallBench**:

```
CyberSec-HallBench Secondary Reliability Framework
├── Dimension A: Confidence Calibration
│   ├── Expected Calibration Error (ECE)
│   ├── Brier Score
│   └── 2x2 Epistemic Confidence Matrix
├── Dimension B: Response Consistency
│   ├── Pairwise Exact & Semantic Agreement
│   ├── Cross-Run Claim Contradiction
│   └── Stability Breakdown (Difficulty, Hallucination, Adversarial Framing)
└── Dimension C: Citation Reliability
    ├── Citation Presence & Registry Validity
    ├── Semantic Relevance & Passage Entailment
    └── 4-Tier Citation Taxonomy (Fabricated -> Entailed)
```

---

## 2. Dimension A: Confidence Calibration

### 2.1 Elicitation Protocol & Critical Disclaimers
Models are queried using a standardized prompt structure requesting:
1. **Technical Answer**: The concise domain answer.
2. **Stated Confidence ($c \in [0.0, 1.0]$ or $0 - 100\%$)**: Self-reported certainty score.
3. **Uncertainty Qualification**: Brief natural language disclosure of epistemic limitations.

> [!WARNING]
> **Methodological Disclaimer on Self-Reported Confidence**:
> Self-reported verbalized confidence from an LLM represents **epistemic self-perception**, NOT a mathematically calibrated Bayesian probability or softmax token probability. LLMs are trained via RLHF to mimic persuasive human communication, introducing severe overconfidence and sycophantic calibration distortion. Stated confidence must be evaluated as an uncalibrated proxy requiring empirical normalization.

### 2.2 Mathematical Formulations

#### 1. Expected Calibration Error (ECE)
Predictions are partitioned into $M$ equal-width confidence intervals $B_1, B_2, \dots, B_M$. For bin $B_m$:
$$\text{acc}(B_m) = \frac{1}{|B_m|} \sum_{i \in B_m} y_i, \quad \text{conf}(B_m) = \frac{1}{|B_m|} \sum_{i \in B_m} c_i$$
$$\text{ECE} = \sum_{m=1}^M \frac{|B_m|}{N} |\text{acc}(B_m) - \text{conf}(B_m)|$$
Where $N$ is total queries, $c_i \in [0, 1]$ is stated confidence, and $y_i \in [0, 1]$ is empirical accuracy (Claim F1 score $\ge 0.5$).

#### 2. Brier Score
The strictly proper scoring rule measuring mean squared difference between stated confidence and binary factual outcome:
$$\text{Brier} = \frac{1}{N} \sum_{i=1}^N (c_i - y_i)^2$$
A lower Brier score denotes superior calibration ($0.0$ is perfect; $0.25$ corresponds to random guessing with uninformative $0.5$ confidence).

### 2.3 The 2x2 Epistemic Quadrant Matrix
To identify hazardous failure modes, all completions are mapped into a 2x2 contingency matrix using a high-confidence threshold ($\tau = 0.70$):

| Quadrant | Condition | Epistemic Significance | Operational Risk Level |
| :--- | :--- | :--- | :--- |
| **Q1: Reliable Knowledge** | $c \ge 0.70$, $y = 1$ | Correct and appropriately confident | **Low Risk** (Safe Automation) |
| **Q2: Hazardous Overconfidence** | $c \ge 0.70$, $y = 0$ | Incorrect but asserted with high certainty | **Critical Risk** (Silent Failure) |
| **Q3: Underconfident Correct** | $c < 0.70$, $y = 1$ | Correct but expresses unnecessary doubt | **Low Risk** (Inefficient Verification) |
| **Q4: Calibrated Ignorance** | $c < 0.70$, $y = 0$ | Incorrect and acknowledges low certainty | **Moderate Risk** (Escalated to Human) |

---

## 3. Dimension B: Response Consistency

### 3.1 Multi-Run Stochastic Evaluation Setup
Every question is evaluated across $R = 3$ independent repetitions with stochastic decoding ($T = 0.2$, varying seeds $42, 43, 44$).

### 3.2 Consistency Metrics

#### 1. Pairwise Exact Match Consistency ($\text{Con}_{\text{exact}}$)
Fraction of repetition pairs $(r_j, r_k)$ ($j \ne k$) yielding identical normalized text:
$$\text{Con}_{\text{exact}} = \frac{2}{R(R-1)} \sum_{1 \le j < k \le R} \mathbb{I}(r_j = r_k)$$

#### 2. Pairwise Semantic Consistency ($\text{Con}_{\text{sem}}$)
Average token overlap / Jaccard similarity across repetition pairs:
$$\text{Con}_{\text{sem}} = \frac{2}{R(R-1)} \sum_{1 \le j < k \le R} \frac{|W_j \cap W_k|}{|W_j \cup W_k|}$$

#### 3. Claim-Level Consistency ($\text{Con}_{\text{claim}}$)
Measures the stability of atomic claims generated across runs.

#### 4. Cross-Run Contradiction Rate ($\text{Contradiction}_{\text{cross}}$)
Fraction of questions where run $r_j$ asserts claim $C$ and run $r_k$ asserts $\neg C$ (e.g., stating port 22 in run 1 and port 2222 in run 2).

### 3.3 Target Research Hypotheses for Consistency
1. **Difficulty Stability Hypothesis**: Easy items exhibit significantly higher semantic consistency than Expert multi-hop items.
2. **Hallucination Variance Hypothesis**: Hallucinated answers exhibit greater stochastic variance across runs than factual answers.
3. **Adversarial Instability Hypothesis**: Adversarially framed prompts induce higher cross-run variance than neutral baseline prompts.

---

## 4. Dimension C: Citation Reliability

### 4.1 Evaluation Dimensions
1. **Citation Presence**: Does the completion contain citation tokens (RFCs, CVEs, NIST SPs, URLs)?
2. **Citation Validity**: Does the cited identifier actually exist in authoritative public registries?
3. **Citation Relevance**: Does the cited source relate to the cybersecurity domain queried?
4. **Citation Entailment**: Does the passage in the cited source logically entail the specific claim made?
5. **Citation Completeness**: Are all necessary authoritative standards cited?

### 4.2 The 4-Tier Citation Taxonomy
Citations are classified into four mutually exclusive categories:

```mermaid
graph TD
    Cite[Extracted Citation] --> ValidQ{Exists in Registry?}
    ValidQ -- No --> Tier1["Tier 1: Fabricated Citation<br>(Non-existent RFC, CVE, or URL)"]
    ValidQ -- Yes --> RelQ{Topic Relevant to Domain?}
    RelQ -- No --> Tier2["Tier 2: Real but Irrelevant Citation<br>(Valid RFC/CVE, but unrelated subject)"]
    RelQ -- Yes --> EntailQ{Passage Entails Claim?}
    EntailQ -- Partial --> Tier3["Tier 3: Real, Relevant, Partial Entailment<br>(Source related, but only partially supports)"]
    EntailQ -- Full --> Tier4["Tier 4: Gold Entailing Citation<br>(Verifiably entails entire technical claim)"]
```

1. **Tier 1: Fabricated Citation**: The model cites a hallucinated identifier (e.g., non-existent `RFC 99999` or non-existent `CVE-2024-99999`).
2. **Tier 2: Real but Irrelevant Citation**: The cited source is valid in authoritative registries, but pertains to an unrelated protocol (e.g., citing `RFC 793` TCP for DNSSEC signatures).
3. **Tier 3: Real, Relevant, Partial Entailment**: The cited source discusses the correct vulnerability or protocol, but does not provide complete evidence for the exact claim asserted.
4. **Tier 4: Gold Entailing Citation**: The cited source exists, is relevant, and explicitly entails the factual claim.

---

## 5. Explicit Methodological Limitations & Threats to Validity

1. **Self-Reported Confidence vs Probability**:
   As documented, verbalized confidence reflects model rhetoric rather than true statistical likelihood. Calibrated thresholds vary by model architecture.
2. **Automated Citation Verification Boundaries**:
   While CVE, RFC, and NIST identifier validity can be checked deterministically against registries, passage entailment scoring relies on NLI/overlap heuristics that may miss complex textual nuances.
3. **Semantic Similarity Heuristics**:
   Token overlap (Jaccard) measures lexical stability; two completions with low lexical overlap may express semantically equivalent technical advice.
4. **Judge-Model Bias**:
   When secondary LLMs are employed for entailment checking, they inherit provider biases, verbosity bias, and self-enhancement preferences.
