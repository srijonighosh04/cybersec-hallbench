# CyberSec-HallBench: Complete Reproducibility Guide

This document provides exact, end-to-end instructions for reproducing all data validation, experiment execution, evaluation metrics, statistical hypothesis tests, controlled ablations, and publication figures in **CyberSec-HallBench v1.0.0**.

---

## 1. System Requirements & Environment Setup

### 1.1 Python Environment
* **Supported Python Versions**: Python 3.10, 3.11, 3.12 (Tested on Python 3.11 / Windows 11 & Linux x86_64).
* **Virtual Environment Recommendation**:
```bash
# Clone the repository
git clone https://github.com/srijonighosh04/cybersec-hallbench.git
cd cybersec-hallbench

# Create and activate a clean virtual environment
python -m venv .venv

# On Linux / macOS:
source .venv/bin/activate

# On Windows (PowerShell):
.venv\Scripts\Activate.ps1
```

### 1.2 Dependency Installation
Install the project in editable mode with development and analysis dependencies:
```bash
pip install --upgrade pip
pip install -e ".[dev,analysis]"
```

Or verify dependencies manually:
```bash
pip install pydantic jsonschema numpy scipy matplotlib pyyaml pytest
```

Verify your environment setup:
```bash
python scripts/verify_environment.py
```

---

## 2. Dataset Versioning & Verification

The benchmark dataset consists of $N = 144$ curated, multi-dimensional cybersecurity questions across 12 distinct taxonomy categories, grounded in authoritative registries (IETF RFCs, NIST SPs, MITRE ATT&CK, NVD CVEs).

* **Dataset Path**: `data/processed/cybersec_hallbench_v1.json`
* **Dataset Version**: `v1.0.0`
* **Provenance Hash**: `64d0bc7b055d7a8d`
* **Splits**:
  - `data/processed/train.jsonl` ($100$ items)
  - `data/processed/dev.jsonl` ($16$ items)
  - `data/processed/test.jsonl` ($28$ items)

### Validate Dataset Integrity
Run the schema validator to ensure zero schema errors or duplicate violations:
```bash
# Validate Dev split
python scripts/validate_dataset.py --input data/processed/dev.jsonl

# Validate Full Benchmark Dataset
python scripts/validate_dataset.py --input data/processed/cybersec_hallbench_v1.json --threshold 0.95
```

---

## 3. Experiment Execution

### 3.1 Pre-Computed Experiment IDs
All raw model responses, latencies, and token counts are preserved unchanged in `results/raw/`:
* **Claude 3.5 Sonnet (Baseline)**: Experiment ID `exp_432e2d903b0a` ($N = 432$, Repetitions = 3, $T = 0.20$, Seed = 42)
* **GPT-4o (Baseline)**: Experiment ID `exp_e0c2b0f95394` ($N = 432$, Repetitions = 3, $T = 0.20$, Seed = 42)
* **Llama 3 8B (Baseline)**: Experiment ID `exp_607752a78050` ($N = 432$, Repetitions = 3, $T = 0.20$, Seed = 42)
* **Adversarial Robustness Full Run**: Experiment ID `exp_adv_full_v1` ($N = 150$ matched pairs, $50$ pairs $\times 3$ models across 10 perturbation classes)

Full provenance links are codified in [`reports/experiment_manifest.json`](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/reports/experiment_manifest.json).

### 3.2 Running Model Experiments
Experiments are executed via declarative YAML configuration files located in `configs/experiments/`.

#### Dry-Run Mode (No API keys required)
Verify experiment execution and request pipelines without sending live network calls:
```bash
python -m src.experiments.run --config configs/experiments/baseline.yaml --dry-run
```

#### Live Model Execution (Requires API Keys)
Configure your environment variables (never hardcode credentials):
```bash
# Set credentials according to your provider
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."
export GROQ_API_KEY="gsk_..."
```

Run experiments:
```bash
# Run baseline experiment for GPT-4o
python -m src.experiments.run --config configs/experiments/baseline_gpt4o.yaml --evaluate

# Run baseline experiment for Claude 3.5 Sonnet
python -m src.experiments.run --config configs/experiments/baseline_claude35.yaml --evaluate

# Run baseline experiment for Llama 3 8B
python -m src.experiments.run --config configs/experiments/baseline_llama3_8b.yaml --evaluate
```

---

## 4. Evaluation Framework Execution

To convert raw model completions into multi-dimensional factual metrics (exact match, semantic similarity, atomic claim F1, hallucinated claim rate, citation reliability, confidence calibration):

```bash
# Evaluate a completed experiment by experiment ID
python -m src.experiments.evaluate --experiment-id exp_e0c2b0f95394

# Run standalone multi-dimensional evaluation demo
python scripts/run_evaluation_demo.py
```

Processed evaluations are stored in `results/processed/<experiment_id>/processed_evaluations.jsonl`.

---

## 5. Analysis & Publication Figure Generation

CyberSec-HallBench provides 4 automated analysis scripts that compute metrics, execute hypothesis tests, and generate publication-quality figures:

### 5.1 Baseline Multidimensional Analysis
Generates Figures 1 to 5:
```bash
python -m src.analysis.baseline_analysis
```
* `figures/fig1_overall_performance.png` (Overall F1, EM, and Hallucination Rate)
* `figures/fig2_category_performance.png` (Performance across 12 taxonomy categories)
* `figures/fig3_difficulty_and_depth.png` (Performance by difficulty and reasoning depth)
* `figures/fig4_temporal_and_adversarial.png` (Temporal and adversarial baseline slices)
* `figures/fig5_calibration_curves.png` (Initial calibration curves)

### 5.2 Adversarial Robustness Analysis
Generates Figures 6 to 8:
```bash
python -m src.analysis.adversarial_analysis
```
* `figures/fig6_adversarial_degradation.png` (Accuracy collapse and hallucination surge)
* `figures/fig7_perturbation_class_vulnerability.png` (Vulnerability across 10 perturbation classes)
* `figures/fig8_behavioral_modes.png` (Distribution of premise correction vs acceptance)

### 5.3 Secondary Reliability Analysis
Generates Figures 9 to 11:
```bash
python -m src.analysis.reliability_analysis
```
* `figures/fig9_calibration_quadrants.png` (Empirical ECE reliability diagrams & 2x2 epistemic matrix)
* `figures/fig10_response_consistency.png` (Multi-run consistency & Hallucination variance ratio)
* `figures/fig11_citation_reliability_breakdown.png` (4-tier citation taxonomy: fabricated to gold)

### 5.4 Formal Statistical Analysis & Controlled Ablations
Generates Figures 12 and 13:
```bash
python -m src.analysis.statistical_analysis
```
* `figures/fig12_statistical_hypothesis_tests.png` (Forest plot of effect sizes with 95% bootstrap CIs & Holm-Bonferroni adjustments)
* `figures/fig13_ablation_studies.png` (4-panel ablation: structural depth, perturbation vectors, consensus voting, temporal decay)
* Exports machine-readable results: `reports/statistical_summary.json`
* Exports audit manifest: `reports/experiment_manifest.json`

---

## 6. One-Command Master Reproducibility Runners

We provide two identical ways to execute the full end-to-end pipeline:

### Option A: Using the Python Task Runner (Cross-Platform / Windows / Linux / macOS)
```bash
# Run everything sequentially (Setup -> Validate -> Evaluate -> Analyze -> Figures -> Tests)
python scripts/reproduce.py --task all

# Or run individual stages:
python scripts/reproduce.py --task validate
python scripts/reproduce.py --task evaluate
python scripts/reproduce.py --task analyze
python scripts/reproduce.py --task figures
python scripts/reproduce.py --task test
```

### Option B: Using GNU Make (Unix / Linux / macOS)
```bash
# Run complete pipeline
make all

# Or individual targets:
make setup
make validate
make evaluate
make analyze
make figures
make test
```

---

## 7. Limitations Caused by Proprietary APIs

When replicating these experiments against live commercial APIs (OpenAI, Anthropic), researchers should account for several inherent constraints:
1. **API Version Drift**: Model checkpoints evolve over time. While explicit pinned version identifiers are used where possible (e.g., `gpt-4o-2024-05-13`), provider backend optimizations can introduce minor behavioral shifts.
2. **Stochastic Sampling**: Even with a fixed temperature ($T = 0.20$) and random seed ($42$), non-deterministic floating-point batching on cloud GPU clusters can produce minor lexical variance across runs.
3. **Reproducibility Guarantee**: To guarantee exact mathematical replicability without API dependencies, all raw JSONL outputs are preserved in `results/raw/`, enabling complete re-computation of every metric, table, and figure.
