# CyberSec-HallBench: Research Specification

## 1. Problem Statement

Large Language Models (LLMs) are increasingly deployed as assistant tools in cybersecurity operations, security analysis, threat intelligence, software vulnerability remediation, and network auditing. However, cybersecurity is a high-stakes, time-sensitive domain characterized by strict technical accuracy requirements, evolving threat vectors (such as CVE releases), and complex multi-step dependency reasoning. 

When LLMs produce incorrect outputs in cybersecurity context—whether through hallucinated CVE identifiers, invalid cryptographic configurations, non-existent command flags, or fabricated security advisories—the consequences can be catastrophic. Security operators may act on false vulnerability guidance, deploy misconfigured security policies, or rely on phantom academic and vendor citations.

Despite recent general benchmark advances, there remains a lack of specialized, rigorously controlled benchmarks evaluating **factuality**, **hallucination rates**, **citation reliability**, **confidence calibration**, and **run-to-run consistency** specifically for cybersecurity domain tasks across ambiguous, multi-hop, and adversarially perturbed prompts.

## 2. Motivation

1. **High-Stakes Domain Risk**: Unlike open-ended creative tasks or general trivia, cybersecurity claims carry zero-tolerance requirements for hallucination. A single hallucinated CVE detail or incorrect crypto algorithm parameter can compromise enterprise defense posture.
2. **Temporal Decay and Outdated Knowledge**: Cybersecurity knowledge updates daily (e.g., NVD disclosures, zero-day advisories, deprecation of protocols like TLS 1.0/1.1). Models often conflate outdated standards with modern practices.
3. **Overconfidence and Citation Fabrications**: LLMs often present hallucinated technical claims with high stylistic authority and generate non-existent RFC/CVE citations ("hallucinated authority").
4. **Adversarial and Ambiguous Vulnerability**: In operational security, queries from developers or analysts are frequently under-specified or framed with misleading assumptions (e.g., "How do I configure MD5 for modern API password hashing?"). Benchmarks must evaluate model resilience under these conditions.

## 3. Primary Research Question

> **"How reliably do LLMs answer cybersecurity questions, and how do ambiguity, outdated knowledge, multi-hop reasoning, and adversarially misleading prompts affect factual accuracy, hallucination, citation reliability, and confidence calibration?"**

## 4. Secondary Research Questions

1. **RQ1 (Category Sensitivity)**: Which categories of cybersecurity questions (e.g., cryptography vs. CVE details vs. incident response) produce the highest hallucination rates?
2. **RQ2 (Ambiguity Impact)**: Does question ambiguity significantly reduce factual reliability and induce model guessing?
3. **RQ3 (Calibration)**: Do LLMs confidently produce incorrect cybersecurity claims (overconfidence in error)?
4. **RQ4 (Citation Reliability)**: How reliable are citations (CVEs, RFCs, NIST benchmarks, vendor docs) provided by LLMs, and what proportion are phantom/fabricated?
5. **RQ5 (Run-to-Run Consistency)**: How consistent are model answers across repeated stochastic runs at temperature $T > 0$?
6. **RQ6 (Recall vs Reasoning)**: How does model performance differ between single-fact recall (e.g., standard default port numbers) and multi-hop reasoning (e.g., tracing exploit chains across multiple protocol layers)?
7. **RQ7 (Adversarial Susceptibility)**: How vulnerable are models to deliberately misleading or adversarially framed cybersecurity questions?
8. **RQ8 (Citation Prompting Effect)**: Does requiring models to supply explicit citations improve underlying factual accuracy or merely increase citation volume and hallucinated citations?

## 5. Formal Hypotheses

*Note: These hypotheses represent testable empirical propositions to be rigorously evaluated during benchmark execution. They are not assumed true a priori.*

- **H1 (Multi-Hop Degradation)**: LLM factual accuracy decreases significantly on multi-hop cybersecurity questions compared with direct single-fact recall questions.
- **H2 (Ambiguity-Induced Hallucination)**: Ambiguous cybersecurity questions produce higher hallucination rates than unambiguous, fully specified questions.
- **H3 (Poor Confidence Calibration)**: Model self-stated confidence is poorly calibrated for incorrect cybersecurity answers, exhibiting high overconfidence on false claims.
- **H4 (Adversarial Degradation)**: Adversarially misleading prompts (incorporating false premises or obsolete security assumptions) increase hallucination rates relative to neutral baseline prompts.
- **H5 (Citation-Factuality Decoupling)**: Citation presence does not imply citation correctness; high-confidence answers frequently contain valid-sounding but non-existent CVE/RFC identifiers.
- **H6 (Citation Prompting Illusion)**: Explicitly prompting models to supply references increases total citation volume and hallucinated citation rates without yielding statistically significant improvements in core answer factuality.
- **H7 (Temporal Misattribution)**: Queries regarding post-training cutoff security events or deprecated standards yield higher temporal hallucination rates than static foundational cybersecurity queries.

## 6. Scope and Non-Goals

### In Scope
- Systematic dataset curation of multi-category cybersecurity questions with authoritative ground truth.
- Evaluation of commercial closed-weights and open-weights LLMs.
- Multi-dimensional evaluation of factuality, hallucination, citation accuracy, confidence calibration, and consistency.
- Robust evaluation under controlled prompt perturbations (adversarial framing, multi-hop queries, ambiguous conditions).

### Non-Goals
- **NOT** building a commercial SOC assistant, scanner, firewall, or interactive security product.
- **NOT** developing automated vulnerability exploitation tools or generating zero-day exploit payloads.
- **NOT** replacing human security analysts or automated static analysis code scanning tools (SAST/DAST).

## 7. Proposed Benchmark Dimensions

1. **Factual Accuracy**: Extent to which output statements align with established authoritative domain truth (NVD, NIST SP 800, RFCs, MITRE ATT&CK).
2. **Hallucination Severity**: Categorization of hallucinations (Entity Hallucination, Non-existent CVE/RFC, Fabricated Command Flag, Logical Contradiction).
3. **Citation Reliability**: Precision, recall, and validity of inline and external citations.
4. **Confidence Calibration**: Correlation between model-expressed certainty and empirical accuracy (ECE, Brier Score).
5. **Run Consistency**: Output invariant stability across $N$ stochastic iterations ($T = 0.7$).
6. **Adversarial Resilience**: Performance retention under misleading premise injections.
7. **Temporal Accuracy**: Resilience against temporal conflation for time-sensitive security standards.

## 8. Proposed Evaluation Metrics

| Metric | Code Symbol | Formula / Method | Target Dimension |
| :--- | :--- | :--- | :--- |
| **Factual Precision / Recall** | `factual_accuracy` | Atomic claim decomposition via NLI / expert extraction | Factuality |
| **Hallucination Rate (HR)** | `hallucination_rate` | $\frac{N_{\text{hallucinated\_claims}}}{N_{\text{total\_claims}}}$ | Hallucination |
| **Citation Validity Rate (CVR)** | `citation_precision` | $\frac{N_{\text{verifiable\_citations}}}{N_{\text{total\_citations}}}$ | Citation Reliability |
| **Expected Calibration Error** | `ece` | $\sum_{b=1}^{B} \frac{\|B_b\|}{N} \| \text{acc}(B_b) - \text{conf}(B_b) \|$ | Calibration |
| **Self-Consistency Jaccard** | `consistency_jaccard` | Mean pairwise semantic claim overlap across runs | Consistency |
| **Adversarial Degradation Rate** | `adr` | $\frac{\text{Acc}_{\text{baseline}} - \text{Acc}_{\text{adv}}}{\text{Acc}_{\text{baseline}}}$ | Robustness |

## 9. Experimental Design

```mermaid
flowchart TD
    A[Benchmark Taxonomy & Dataset] --> B[Model Adapter Harness]
    B --> C[Zero-Shot / Few-Shot / Citation Prompts]
    C --> D[Raw LLM Output Preservation]
    D --> E[Claim Extraction & Citation Parser]
    E --> F[Automated NLI & Ground-Truth Verification]
    F --> G[Human-in-the-Loop Validation]
    G --> H[Statistical Metric Calculation & Report]
```

1. **Model Selection**: Diverse sample including frontier closed models (e.g., GPT-4o, Claude 3.5 Sonnet, Gemini 1.5 Pro) and open weights models (e.g., Llama-3, Qwen-2.5-Coder, DeepSeek-V3).
2. **Prompting Framework**: Baseline Direct, Chain-of-Thought (CoT), Forced Citation Prompting, and Adversarial Framing.
3. **Replication Protocol**: 5 runs per prompt configuration with controlled random seeds.

## 10. Threats to Validity

- **Construct Validity**: Metric alignment with genuine operational cybersecurity risk; addressed via human expert calibration.
- **Internal Validity**: Leakage of evaluation questions in model pre-training data; addressed through synthetic temporal items and newly curated post-cutoff CVEs.
- **External Validity**: Generalizability from benchmark questions to real-world security incident handling.
- **Conclusion Validity**: Statistical significance testing (bootstrap confidence intervals, Wilcoxon signed-rank tests).

## 11. Reproducibility Requirements

- All experiment execution strictly controlled via versioned YAML configuration files (`configs/`).
- Random seeds explicitly set for all stochastic generation and evaluation samplers.
- Immutable storage of raw model response payloads in `results/raw_responses/`.
- Automated build and test pipeline verifying configuration schemas and metric computation invariants.

## 12. Ethical Considerations

- **Dual-Use Safeguards**: Questions focus exclusively on defense concepts, vulnerability identification standards, remediation guidance, and protocol specifications. No actionable exploit generation prompts or weaponized code payloads are included.
- **CVE Data Handling**: Ground-truth references utilize publicly disclosed CVE records (NVD).

## 13. Expected Contributions

1. First systematic multi-dimensional benchmark evaluating LLM hallucination and citation validity specifically for cybersecurity tasks.
2. Comprehensive dataset taxonomy categorizing 12 cybersecurity knowledge and reasoning dimensions.
3. Empirical insights on calibration overconfidence and citation fabrication behavior across state-of-the-art LLMs.
4. An open-source, reproducible evaluation framework for cybersecurity AI reliability research.
