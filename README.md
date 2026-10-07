# CyberSec-HallBench

**A Benchmark for Evaluating Factuality, Hallucination, Citation Reliability, and Consistency in Large Language Models for Cybersecurity**

---

## 📌 Project Overview

`CyberSec-HallBench` is an open research benchmark designed to rigorously measure and analyze the factual accuracy, hallucination rate, citation validity, confidence calibration, and output consistency of Large Language Models (LLMs) when operating on cybersecurity tasks.

As LLMs are rapidly integrated into Security Operations Centers (SOCs), vulnerability management workflows, and code auditing tools, understanding their failure modes is critical. Uncritical reliance on hallucinated security guidance, non-existent CVE identifiers, or invalid configuration parameters introduces severe operational risks.

This project is a scientific benchmark framework intended for empirical evaluation and scholarly research. It is **not** a commercial product or automated exploitation tool.

---

## 🎯 Primary & Secondary Research Questions

### Primary Research Question
> **"How reliably do LLMs answer cybersecurity questions, and how do ambiguity, outdated knowledge, multi-hop reasoning, and adversarially misleading prompts affect factual accuracy, hallucination, citation reliability, and confidence calibration?"**

### Secondary Research Questions
1. **Category Breakdown**: Which categories of cybersecurity questions produce the highest hallucination rates?
2. **Ambiguity Impact**: Does ambiguity significantly reduce factual reliability?
3. **Overconfidence**: Do LLMs confidently produce incorrect cybersecurity claims?
4. **Citation Reliability**: How reliable are citations (CVEs, RFCs, NIST guidelines) provided by LLMs?
5. **Consistency**: How consistent are model answers across repeated stochastic runs?
6. **Recall vs. Reasoning**: How does performance differ between direct factual recall and multi-hop reasoning?
7. **Adversarial Vulnerability**: How vulnerable are models to deliberately misleading or adversarially framed prompts?
8. **Citation Prompting Effect**: Does requiring explicit citations improve underlying factual accuracy or merely increase citation volume?

---

## 🚀 Current Project Status

- [x] **Phase 1: Research Specification & Architecture Setup** (Complete)
  - Established formal research specification ([`docs/research_specification.md`](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/docs/research_specification.md))
  - Defined draft benchmark taxonomy ([`docs/benchmark_taxonomy_draft.md`](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/docs/benchmark_taxonomy_draft.md))
  - Architected modular repository structure and environment verification harnesses
- [ ] **Phase 2: Systematic Literature Review & Taxonomy Refinement** (Upcoming)
- [ ] **Phase 3: Dataset Curation & Ground-Truth Annotation** (Upcoming)
- [ ] **Phase 4: Adapter Implementation & Model Baseline Runs** (Upcoming)
- [ ] **Phase 5: Metric Evaluation & Statistical Report** (Upcoming)

---

## 📁 Repository Structure

```text
cybersec-hallbench/
├── README.md                          # High-level project documentation
├── LICENSE                            # MIT License
├── pyproject.toml                     # Package dependencies and configuration
├── .gitignore                         # Git ignore patterns
├── configs/                           # Experiment YAML configuration files
│   └── default_config.yaml
├── data/                              # Data storage directory
│   ├── raw/                           # Raw immutable source data dumps
│   ├── interim/                       # Intermediate transformed states
│   ├── processed/                     # Final benchmark datasets
│   └── README.md                      # Data governance & specifications
├── docs/                              # Formal research documentation
│   ├── research_specification.md      # Problem statement, hypotheses, metrics
│   └── benchmark_taxonomy_draft.md    # 12-category taxonomy draft
├── src/                               # Core Python source package
│   ├── data/                          # Data loaders & Pydantic schemas
│   ├── evaluation/                    # Metric calculation modules
│   ├── models/                        # LLM provider adapter interfaces
│   ├── experiments/                   # Experiment execution runners
│   ├── analysis/                      # Statistical analysis utilities
│   └── utils/                         # Config loading & seed utilities
├── tests/                             # Automated test suite
├── notebooks/                         # Exploratory data analysis notebooks
├── experiments/                       # Experiment manifests & registries
├── results/                           # Evaluation outputs and raw logs
├── figures/                           # Paper charts and visualizations
├── reports/                           # Research notes and literature reviews
│   └── literature/
└── scripts/                           # Utility & verification scripts
    └── verify_environment.py
```

---

## 🧬 Reproducibility Philosophy & Research Rules

To ensure scientific rigor and strict empirical integrity, this repository enforces the following research principles:

1. **No Synthetic Results**: Never fabricate accuracy numbers or benchmark scores in documentation.
2. **Explicit Seed Control**: All stochastic evaluations and sampling processes are tied to explicit random seeds (`seed: 42`).
3. **Raw Output Preservation**: Raw model outputs are retained immutably in `results/raw_responses/` for auditability.
4. **Data Isolation**: Raw data (`data/raw/`) remains separate from transformed and processed datasets.
5. **Declarative Configuration**: Every experiment run is fully specified via version-controlled YAML files in `configs/`.
6. **No Secret Leaks**: API keys, credentials, and sensitive configurations are strictly excluded from version control.

---

## ⚙️ Quickstart & Environment Verification

### Prerequisites
- Python >= 3.9

### Installation & Setup

1. **Clone the repository and install in editable mode**:
   ```bash
   pip install -e .[dev]
   ```

2. **Verify Environment Setup**:
   ```bash
   python scripts/verify_environment.py
   ```

3. **Run Automated Test Suite**:
   ```bash
   pytest
   ```

---

## 📜 License

This research project is licensed under the [MIT License](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/LICENSE).
