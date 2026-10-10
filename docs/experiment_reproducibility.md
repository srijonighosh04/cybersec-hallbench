# CyberSec-HallBench: Experiment Reproducibility Guide

## Executive Summary & Overview

Reproducibility is a fundamental prerequisite for empirical LLM benchmark research. **CyberSec-HallBench** provides a fully deterministic, auditable, and provider-agnostic model evaluation infrastructure designed specifically for cybersecurity factuality and hallucination research.

This document outlines the architecture, configuration protocol, execution steps, and verification procedures required for independent researchers to reproduce any evaluation experiment conducted within the **CyberSec-HallBench** framework.

---

## Key Reproducibility Guarantees

1. **Deterministic Hashing**: Every experiment configuration maps to a unique, immutable SHA-256 `experiment_id` (`exp_<hash_prefix>`).
2. **Provider Abstraction**: A unified `ModelClient` interface supports OpenAI, Anthropic, Google Gemini, Ollama, and Mock providers while enforcing zero API key hardcoding.
3. **Immutable Raw Logging**: Raw model text outputs are recorded verbatim prior to metric extraction in `results/raw/<experiment_id>/raw_responses.jsonl`.
4. **Resumable Execution**: Interrupted experiments automatically resume from the last completed request without duplicating API calls or altering random seeds.
5. **Disk Response Caching**: Disk-backed caching (`results/cache/model_cache.jsonl`) prevents re-querying identical prompts across experiment iterations unless explicitly forced via `--force`.
6. **Dry-Run Validation**: A `--dry-run` flag allows researchers to inspect prompt formatting, request counts, and execution plans prior to consuming API quota.

---

## Directory & File Structure Standards

Experiments generate structured, self-contained output directories organized by `experiment_id`:

```
cybersec-hallbench/
├── configs/
│   ├── models.yaml                      # Provider & model registry
│   └── experiments/
│       ├── baseline.yaml                # Direct zero-shot baseline config
│       ├── fewshot.yaml                 # Few-shot prompting config
│       ├── forced_citation.yaml         # Mandatory source citation config
│       └── adversarial.yaml             # Misleading premise evaluation config
├── data/
│   └── processed/
│       └── cybersec_hallbench_v1.json   # Ground-truth benchmark items
├── results/
│   ├── cache/
│   │   └── model_cache.jsonl            # Global disk-backed response cache
│   ├── raw/
│   │   └── exp_<hash>/
│   │       ├── experiment_metadata.json # Hash, model, seed, timestamp metadata
│   │       └── raw_responses.jsonl      # Unchanged raw model outputs
│   ├── processed/
│   │   └── exp_<hash>/
│   │       └── processed_evaluations.jsonl # Item-level multi-dimensional metrics
│   └── aggregated/
│       └── exp_<hash>/
│           └── summary_report.json      # Aggregate benchmark evaluation metrics
```

---

## Model Provider Configuration & Security Protocol

### Zero-Hardcoding Security Policy
API keys must **never** be stored in source code or configuration files. Providers read credentials exclusively from environment variables:

| Provider | Environment Variable | Config Class |
| :--- | :--- | :--- |
| **Mock** | *None* (Offline) | `MockModelAdapter` |
| **OpenAI** | `OPENAI_API_KEY` | `OpenAIAdapter` |
| **Anthropic** | `ANTHROPIC_API_KEY` | `AnthropicAdapter` |
| **Google Gemini** | `GEMINI_API_KEY` | `GoogleAdapter` |
| **Ollama** | *None* (`http://localhost:11434`) | `OllamaAdapter` |

### Setting Credentials (Linux/macOS)
```bash
export OPENAI_API_KEY="sk-..."
export ANTHROPIC_API_KEY="sk-ant-..."
export GEMINI_API_KEY="AIzaSy..."
```

### Setting Credentials (Windows PowerShell)
```powershell
$env:OPENAI_API_KEY="sk-..."
$env:ANTHROPIC_API_KEY="sk-ant-..."
$env:GEMINI_API_KEY="AIzaSy..."
```

---

## Experiment Configuration Schema

Every experiment is defined declaratively via YAML under `configs/experiments/`.

### Required Fields Specification

| Field | Type | Description |
| :--- | :--- | :--- |
| `experiment_name` | string | Descriptive name of the experiment run |
| `benchmark_version` | string | Semantic version of the benchmark dataset (e.g., `v1.0.0`) |
| `model.name` | string | Exact model identifier (e.g., `gpt-4o`, `claude-3-5-sonnet-20241022`, `mock-model`) |
| `model.provider` | string | Provider key (`mock`, `openai`, `anthropic`, `google`, `ollama`) |
| `model.max_tokens` | integer | Maximum completion token budget per request |
| `prompt_template` | string | Identifier for prompt structure (`baseline_zero_shot`, `few_shot`, `forced_citation`, `adversarial`) |
| `system_prompt` | string | System prompt instruction supplied to the model |
| `user_prompt_template` | string | Template string containing `{question}` placeholder |
| `temperature` | float | Generation temperature (e.g. `0.0` for deterministic decoding) |
| `number_of_repetitions` | integer | Number of repeated runs per prompt for consistency evaluation |
| `random_seed` | integer | Base random seed (incremented per repetition: `seed + repetition`) |
| `evaluator_version` | string | Evaluator engine version (e.g., `v1.0.0`) |
| `dataset_path` | string | Relative path to benchmark ground-truth JSON dataset |

---

## Step-by-Step Reproduction Instructions

### Step 1: Clone Repository & Install Dependencies
```bash
git clone https.github.com/srijonighosh04/cybersec-hallbench.git
cd cybersec-hallbench
python -m pip install -r requirements.txt
```

### Step 2: Validate Environment & Infrastructure with Dry-Run
Run a dry-run to verify prompt rendering, total request counts, and configuration hashing without invoking paid external APIs:

```bash
python -m src.experiments.run --config configs/experiments/baseline.yaml --dry-run
```

*Expected Output:*
```json
{
  "dry_run": true,
  "experiment_id": "exp_bb822e50caad",
  "config_hash": "bb822e50caad4b25a744d7e8c0b1abb5b3ceb3459924fc7ba320891b045a238b",
  "total_planned_requests": 15
}
```

### Step 3: Run Baseline Model Inference (Offline / Mock Mode)
```bash
python -m src.experiments.run --config configs/experiments/baseline.yaml --evaluate
```

### Step 4: Run Live LLM Provider Experiment (e.g. OpenAI / Anthropic)
1. Ensure `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` is exported.
2. Edit or specify model in experiment config file:
```yaml
model:
  name: "gpt-4o"
  provider: "openai"
  max_tokens: 1024
```
3. Execute run CLI:
```bash
python -m src.experiments.run --config configs/experiments/baseline.yaml --evaluate
```

### Step 5: Evaluate Raw Responses Independently
If raw model responses were generated previously, re-evaluate them at any time using either the experiment ID or configuration path:

```bash
# Evaluate by Experiment ID
python -m src.experiments.evaluate --experiment-id exp_bb822e50caad

# Evaluate by Config Path
python -m src.experiments.evaluate --config configs/experiments/baseline.yaml
```

---

## Resumable Execution & Cache Management

- **Automatic Resume**: If an experiment run is interrupted, re-executing `python -m src.experiments.run --config <file>` automatically skips completed requests found in `results/raw/<experiment_id>/raw_responses.jsonl`.
- **Force Re-Execution**: To bypass completed logs and force fresh API calls:
  ```bash
  python -m src.experiments.run --config configs/experiments/baseline.yaml --force
  ```

---

## Verification & Suite Testing

To verify code integrity, test suite execution, and model client mocks:

```bash
python -m pytest
```

All 46 unit tests across model adapters, caching, schemas, deduplication, atomic claim evaluation, and metrics calculation must pass cleanly.
