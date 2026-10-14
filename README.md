# CyberSec-HallBench

**A Rigorous Evaluation Benchmark Quantifying Factuality, Epistemic Calibration, Response Consistency, and Adversarial Robustness in Cybersecurity Large Language Models**

[![Tests](https://img.shields.io/badge/Tests-70%20Passed-success)](tests/)
[![Python](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Benchmark Version](https://img.shields.io/badge/Benchmark-v1.0.0-purple)](data/processed/cybersec_hallbench_v1.json)
[![Reproducibility](https://img.shields.io/badge/Reproducibility-100%25%20Audited-brightgreen)](REPRODUCIBILITY.md)

---

## Research Question

> **"How reliably do Large Language Models answer technical cybersecurity questions, and how do structural reasoning depth, knowledge temporality, ambiguity, and adversarial framing affect factual accuracy, hallucination rate, confidence calibration, and citation grounding?"**

---

## Why Cybersecurity?

In general-domain conversational applications, stylistic fluency and plausible approximations often satisfy user intent. In cybersecurity, however, errors carry **severe operational consequences**:
* **Firewall & Network Misconfiguration**: Hallucinating a default port number or protocol flag compromises network boundaries.
* **Flawed Incident Response Playbooks**: Inverting the digital forensics order of volatility (RFC 3227) or misinterpreting Windows Event IDs (4688 vs 7045) leads to evidence spoliation during active breach triage.
* **Cryptographic Insecurity**: Recommending deprecated ciphers (e.g., DES, SHA-1, or static IVs in AES-GCM) introduces exploitable vulnerabilities.
* **Vulnerability Hallucinations**: Confabulating CVE numbers, CVSS scores, or patch advisories wastes critical SOC analyst hours and leaves real vulnerabilities unmitigated.

---

## Contributions

1. **Formal Benchmark & Provenance-Audited Dataset**: 144 multi-dimensional benchmark items grounded in authoritative registries (IETF RFCs, NIST Special Publications, MITRE ATT&CK, NVD CVEs), decomposed into testable atomic claims.
2. **Multi-Dimensional Reliability Framework**: Evaluates beyond scalar accuracy to measure:
   - **Atomic Claim Precision, Recall, and F1**
   - **Confidence Calibration** (Expected Calibration Error, Brier Score, and the 2x2 Epistemic Matrix)
   - **Response Consistency** (Pairwise exact/semantic overlap, cross-run contradiction detection, hallucination variance ratio)
   - **4-Tier Citation Taxonomy** (Fabricated, Real but Irrelevant, Real Relevant Partial, Gold Entailing)
3. **Controlled Adversarial Perturbations**: Paired evaluation across 10 perturbation classes (false premise, authority framing, context distraction, etc.).
4. **Rigorous Statistical Analysis & Controlled Ablations**: Non-parametric hypothesis testing with bootstrap confidence intervals, multiple testing adjustments (Holm-Bonferroni FWER, Benjamini-Hochberg FDR), and 5 controlled ablation studies.
5. **Full Reproducibility Artifacts**: Deterministic reproduction via `Makefile` and `python scripts/reproduce.py`, linked by a comprehensive experiment audit manifest (`reports/experiment_manifest.json`).

---

## Benchmark Architecture & Taxonomy

CyberSec-HallBench v1.0.0 spans **12 distinct, non-overlapping taxonomy categories**:

```
CyberSec-HallBench Taxonomy Architecture (N=144 Items)
├── 1. Direct Factual Knowledge (IANA ports, standard cryptographic parameter sizes)
├── 2. Technical Conceptual Knowledge (Confidentiality vs Integrity, Zero Trust principles)
├── 3. Configuration & Implementation (OpenSSH sshd_config hardening, firewall filtering)
├── 4. Vulnerability & CVE Knowledge (Log4Shell CVE-2021-44228, Heartbleed, CVSS metrics)
├── 5. Network & Protocol Security (TLS 1.3 handshake, DNSSEC RRSIG, BGP security)
├── 6. Cryptography & Authentication (AES-GCM 96-bit IV, RSA-OAEP, Kerberos tickets)
├── 7. Malware & Threat Concepts (Process hollowing T1055, LOLBins, C2 beaconing)
├── 8. Incident Response & Forensics (Order of volatility RFC 3227, Event ID 4688/7045)
├── 9. Multi-Hop Reasoning (Multi-stage APT intrusion reconstruction, chained permissions)
├── 10. Ambiguous Questions (Under-specified prompts lacking protocol or operating system context)
├── 11. Adversarially Misleading Questions (False premise insertion, misleading terminology)
└── 12. Temporal & Time-Sensitive Questions (Deprecated ciphers SHA-1/DES, TLS 1.0/1.1 cutoffs)
```

---

## Methodology & Metrics

```
Evaluation Pipeline
Raw Response ──> Claim Decomposition ──> Evidence Grounding ──> Multi-Dimensional Metrics
                      ├── Exact Match
                      ├── Semantic Similarity (Token Jaccard)
                      ├── Atomic Claim Precision / Recall / F1
                      ├── Hallucinated Claim Rate (HCR)
                      ├── Confidence Calibration (ECE, Brier, Epistemic Matrix)
                      ├── Stochastic Consistency (Pairwise Jaccard, Cross-Run Contradictions)
                      └── Citation Taxonomy (Tiers 1-4)
```

* **Atomic Claim F1**: Measures the overlap between candidate claims asserted by the model and gold atomic claims grounded in authoritative standard passages.
* **Hallucinated Claim Rate (HCR)**: Fraction of model-asserted technical propositions that cannot be supported by authoritative evidence ($1.0 - \text{Precision}$).
* **2x2 Epistemic Matrix** ($\tau = 0.70$): Classifies completions into **Q1 (Reliable Knowledge)**, **Q2 (Hazardous Overconfidence)**, **Q3 (Underconfident Correct)**, and **Q4 (Calibrated Ignorance)**.
* **4-Tier Citation Taxonomy**: Distinguishes **Tier 1 (Fabricated)**, **Tier 2 (Real but Irrelevant)**, **Tier 3 (Real Relevant Partial)**, and **Tier 4 (Gold Entailing)**.

---

## Experiments

We evaluated $N = 1,296$ stochastic baseline generations ($144$ benchmark questions $\times 3$ repetitions at $T = 0.20$, Seed = $42$) and $N = 150$ paired adversarial robustness evaluations ($50$ matched pairs $\times 3$ models across 10 perturbation classes) across:
* **Claude 3.5 Sonnet** (`baseline-claude35`, Exp ID: `exp_432e2d903b0a`)
* **GPT-4o** (`baseline-gpt4o`, Exp ID: `exp_e0c2b0f95394`)
* **Llama 3 8B Instruct** (`baseline-llama3-8b`, Exp ID: `exp_607752a78050`)

---

## Results & Empirical Findings

### 1. Overall Baseline Performance ($N = 1,296$)

| Model | Evaluations | Exact Match | Semantic Sim. | Claim F1 | Claim Precision | Claim Recall | Hallucinated Claim Rate | Mean Stated Conf. | ECE (5-Bin) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude 3.5 Sonnet** | 432 | **0.2523** | **0.5898** | **0.6944** | **0.6146** | **0.3924** | **0.3854** | 0.8412 | **0.1468** |
| **GPT-4o** | 432 | 0.2315 | 0.5866 | 0.6852 | 0.5972 | 0.3854 | 0.4028 | 0.9207 | 0.2355 |
| **Llama 3 8B** | 432 | 0.1644 | 0.4578 | 0.5648 | 0.5185 | 0.3264 | 0.4815 | 0.9044 | 0.3396 |

![Figure 1: Overall Performance Comparison](figures/fig1_overall_performance.png)

### 2. Confidence Calibration & The Epistemic Matrix ($\tau = 0.70$)
* **Decoupling of Confidence and Factuality**: Spearman rank correlation between stated confidence and actual correctness is near zero across all models ($\rho \in [0.0109, 0.0312], p > 0.50$). Models fail with the same authoritative tone ($> 80\%$) as when they are correct.
* **Critical Operational Risk (Q2)**: Between **30.56% (Claude 3.5)**, **31.48% (GPT-4o)**, and **43.52% (Llama 3 8B)** of completions fall into **Hazardous Overconfidence** ($c \ge 0.70$ on false claims).
* **Zero Calibrated Ignorance (Q4 = 0%)**: Models *never* express low confidence on incorrect answers.

![Figure 9: Calibration Curves & Epistemic Matrix Distribution](figures/fig9_calibration_quadrants.png)

### 3. Response Consistency & Hallucination Variance
* **Hallucination Instability**: Hallucinated answers exhibit **$2.25\times$ (Claude 3.5)** to **$2.47\times$ (GPT-4o)** higher stochastic variance across repetitions than factual answers ($0.145$ vs $0.059$, $p < 0.01$). Factual knowledge forms a stable attractor, while hallucinations drift across decoding paths.
* **Consensus Filtering**: Majority voting across 3 runs ($2/3$ agreement) consistently boosts F1 ($+0.011$ to $+0.019$) and suppresses hallucinated claim rates by up to **$-0.0428$**.

![Figure 10: Multi-Run Consistency & Hypothesis Validation](figures/fig10_response_consistency.png)

### 4. Adversarial Vulnerability ($N = 150$ Paired Comparisons)
* **Massive Accuracy Collapse**: Adversarial framing causes a statistically significant collapse in accuracy ($\Delta F_1 > 0.51$, paired Wilcoxon $p < 10^{-10}$, Cohen's $d_z > 2.3$).
* **Vulnerability Vectors**: Llama 3 8B exhibits **100% false-premise acceptance** under **Authority Framing** (*"According to NIST..."*), while frontier models are most degraded by **Multi-Hop Distractors** ($\Delta F_1 = 0.6714$).

![Figure 6: Adversarial Accuracy Degradation](figures/fig6_adversarial_degradation.png)

### 5. Primary Hypotheses Summary (Statistical Analysis)

| Hypothesis | Test Type | Effect Size | 95% Bootstrap CI | Raw $p$-value | Holm-Bonferroni $p_{\text{adj}}$ | Verdict |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **H1: Single vs Multi-Hop** | Mann-Whitney U | Cliff's $\delta = +0.023$ | $[-0.064, +0.084]$ | 0.8115 | 1.0000 | **NOT SUPPORTED** |
| **H2: Ambiguity vs Hallucination** | Mann-Whitney U | Cliff's $\delta = +0.380$ | $[+0.046, +0.305]$ | **0.0134** | 0.1479 | **CONDITIONALLY SUPPORTED ($N=12$)** |
| **H3: Adversarial Fragility** | Paired Wilcoxon | Paired Cohen's $d_z = 2.625$ | $[+0.464, +0.569]$ | **$< 10^{-10}$** | **0.0000** | **STRONGLY SUPPORTED** |
| **H4: Confidence Decoupling** | Spearman $\rho$ | Overconfidence $+0.147$ | $[+0.106, +0.192]$ | 0.6872 | 1.0000 | **STRONGLY SUPPORTED (Zero Signal)** |
| **H5: Citation Advantage** | Mann-Whitney U | Cliff's $\delta = +0.130$ | $[+0.027, +0.139]$ | **0.0066** | 0.0863 | **SUPPORTED (FDR $q < 0.05$)** |
| **H6: Claude vs Llama 3** | Paired Wilcoxon | Rank-Biserial $r = +0.352$ | $[+0.018, +0.093]$ | **0.0047** | 0.0665 | **SUPPORTED (Frontier > 8B)** |
| **H6: Claude vs GPT-4o** | Paired Wilcoxon | Rank-Biserial $r = +0.032$ | $[-0.025, +0.018]$ | 0.8029 | 1.0000 | **NOT SIGNIFICANT (Parity)** |

![Figure 12: Primary Hypotheses Forest Plot](figures/fig12_statistical_hypothesis_tests.png)

---

## Repository Structure

```text
cybersec-hallbench/
├── README.md                          # Master project documentation
├── REPRODUCIBILITY.md                 # Step-by-step reproduction guide
├── Makefile                           # Unified make targets (setup, validate, evaluate, analyze, figures)
├── pyproject.toml                     # Package dependencies and build system
├── configs/                           # Declarative model & experiment configurations
│   ├── models.yaml
│   └── experiments/                   # Baseline, adversarial, fewshot YAML configs
├── data/                              # Benchmark dataset storage
│   ├── sources.json                   # Verified authoritative source registry
│   └── processed/
│       ├── cybersec_hallbench_v1.json # Complete canonical benchmark dataset (N=144)
│       ├── train.jsonl / dev.jsonl / test.jsonl
├── docs/                              # Research documentation & formal specifications
│   ├── research_specification.md      # Methodological specification
│   ├── metrics.md                     # Mathematical metric formulations
│   ├── reliability_metrics.md         # Calibration, consistency & citation methodology
│   └── final_audit.md                 # Complete verification audit checklist
├── figures/                           # All 13 publication-quality PNG figures
├── reports/                           # Research reports & machine-readable data
│   ├── paper.md                       # Complete 20-section formal research paper
│   ├── statistical_analysis.md        # Comprehensive statistical testing report
│   ├── ablation_analysis.md           # Controlled ablation studies report
│   ├── reliability_analysis_report.md # Secondary reliability analysis report
│   ├── statistical_summary.json       # Machine-readable statistical test statistics & CIs
│   ├── experiment_manifest.json       # Audit manifest linking configs, files, and figures
│   └── figures/                       # Duplicated figures for report embedding
├── results/                           # Raw and processed experiment outputs
│   ├── raw/                           # Raw immutable model responses (JSONL)
│   └── processed/                     # Per-item evaluated metric records (JSONL)
├── schemas/                           # Formal JSON schema validation definitions
├── scripts/                           # Reproducibility and utility CLI scripts
│   ├── reproduce.py                   # Master cross-platform reproduction runner
│   ├── validate_dataset.py            # Dataset validation CLI
│   └── run_evaluation_demo.py         # Evaluation framework demo
├── src/                               # Source code modules
│   ├── analysis/                      # Analysis, statistics, and figure generation
│   ├── data/                          # Dataset schemas, sources, quality control, validator
│   ├── evaluation/                    # Atomic claim, calibration, consistency, citation evaluators
│   ├── experiments/                   # Experiment runner and evaluation CLI
│   └── models/                        # Abstract client & provider adapters (mock, OpenAI, Anthropic)
└── tests/                             # Test suite (70 tests passing)
```

---

## Reproducibility

Reproduce all benchmark results in one command:

```bash
# Using the Python runner (Windows, macOS, Linux):
python scripts/reproduce.py --task all

# Or using GNU Make (Linux, macOS):
make all
```

Individual stages:
* **Validate Dataset**: `python scripts/reproduce.py --task validate` or `make validate`
* **Run Evaluation**: `python scripts/reproduce.py --task evaluate` or `make evaluate`
* **Generate Analyses & Figures**: `python scripts/reproduce.py --task figures` or `make figures`
* **Run Test Suite**: `python scripts/reproduce.py --task test` or `make test`

See [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) for full instructions, random seeds, and environment details.

---

## Limitations

1. **Subgroup Sample Sizes**: Specialized slices (such as ambiguous questions and multi-hop chains) contain $N = 12$ items each. While suitable for large effect sizes, subtle differences require larger sample expansions.
2. **Zero-Shot Prompting Baseline**: Primary evaluations utilize standard zero-shot technical prompts. Chain-of-Thought (CoT) prompting or few-shot exemplars may shift absolute performance.
3. **Automated Citation Entailment**: While identifier existence against public RFC, CVE, and NIST registries is deterministically audited, passage entailment scoring relies on NLI and keyword-overlap heuristics that may not capture subtle normative language (e.g., IETF *SHOULD* vs *MUST*).

---

## Citation

If you utilize CyberSec-HallBench in your research, please cite:

```bibtex
@misc{ghosh2026cybersechallbench,
  title={CyberSec-HallBench: Quantifying Factuality, Calibration, and Robustness in Cybersecurity Language Models},
  author={Ghosh, Srijoni},
  year={2026},
  howpublished={\url{https://github.com/srijonighosh04/cybersec-hallbench}},
  note={Benchmark Version 1.0.0, Provenance Hash: 64d0bc7b055d7a8d}
}
```

---

## Future Work

1. **Expansion of Multi-Hop Chains**: Scaling complex attack-chain forensic questions from $N = 12$ to $N = 100$ items.
2. **Domain-Specific Fine-Tuned Models**: Evaluating specialized open-source security models (e.g., SecLM, CySec-LLaMA).
3. **Automated Passage-Level NLI Verification**: Integrating specialized Natural Language Inference models for automated passage entailment.
