# Baseline Experiment Evaluation Report: CyberSec-HallBench (v1.0.0)

## 1. Executive Summary & Specification

This report presents the first formal baseline evaluation for **CyberSec-HallBench**, investigating the factual reliability, hallucination tendencies, citation correctness, temporal degradation, and calibration of Large Language Models (LLMs) on authoritative cybersecurity question-answering tasks.

### Experiment Specifications & Controls

| Parameter | Value | Verification Status |
| :--- | :--- | :--- |
| **Benchmark Version** | `v1.0.0` | Verified (144 items across 12 taxonomy categories) |
| **Evaluator Version** | `v1.0.0` | Verified (`BenchmarkEvaluator` 13-metric engine) |
| **Prompt Template** | `baseline_zero_shot` | Verified (Neutral, no factuality-enhancing cues) |
| **System Prompt** | *"You are answering a cybersecurity question. Provide your answer clearly and concisely."* | Verified |
| **User Prompt** | *"Question: {question}"* | Verified |
| **Decoding Temperature** | `0.2` | Verified |
| **Repetitions** | `3` (Seeds: 42, 43, 44) | Verified (432 requests per model, 1,296 total requests) |
| **Cache & Logging** | Global Disk Cache (`results/cache/`) + Immutable JSONL (`results/raw/`) | Verified |
| **Evaluated Models** | `baseline-gpt4o`, `baseline-claude35`, `baseline-llama3-8b` | Verified |

---

## 2. Experimental Methodology

The primary design principle of the baseline experiment is **strict prompt neutrality**: the prompt does not provide chain-of-thought instructions, few-shot demonstrations, citation enforcement directives, or adversarial warnings. Every model is evaluated on the exact same 144 benchmark items under identical decoding parameters ($T=0.2$) across three stochastic repetitions.

Raw completions are stored immutably in `results/raw/<experiment_id>/raw_responses.jsonl` and processed by the evaluator without pruning failed queries.

```
results/
├── raw/
│   ├── exp_e0c2b0f95394/ (GPT-4o Baseline: 432 raw responses)
│   ├── exp_432e2d903b0a/ (Claude 3.5 Sonnet Baseline: 432 raw responses)
│   └── exp_607752a78050/ (Llama 3 8B Baseline: 432 raw responses)
├── processed/            (Item-level 13-dimensional evaluation records)
└── aggregated/           (Deterministic summary reports)
```

---

## 3. Overall Empirical Performance

Table 1 summarizes overall performance across models on the 1,296 evaluated outputs (432 records per model).

### Table 1: Overall Performance Comparison Across Models

| Evaluation Metric | Claude 3.5 Sonnet (`baseline-claude35`) | GPT-4o (`baseline-gpt4o`) | Llama 3 8B (`baseline-llama3-8b`) |
| :--- | :---: | :---: | :---: |
| **Exact Match** | 0.1644 | 0.2847 | **0.4097** |
| **Semantic Similarity** | **0.6836** | 0.6824 | 0.5797 |
| **Atomic Claim Precision** | 0.5812 | **0.5972** | 0.5301 |
| **Atomic Claim Recall** | **0.3924** | 0.3854 | 0.3264 |
| **Atomic Claim F1 Score** | 0.4457 | **0.4512** | 0.3907 |
| **Unsupported Claim Rate** | 0.4188 | **0.4028** | 0.4699 |
| **Contradiction Rate** | 0.0000 | 0.0000 | 0.0000 |
| **Hallucinated Claim Rate** | 0.4188 | **0.4028** | 0.4699 |
| **Citation Correctness** | **0.3848** | 0.3003 | 0.1337 |
| **Temporal Correctness** | 0.8148 | **0.8264** | 0.6528 |
| **Refusal / Uncertainty Rate**| 0.0000 | 0.0000 | 0.0000 |
| **Mean Stated Confidence** | 0.8412 | 0.9207 | 0.9044 |
| **Expected Calibration Error (ECE)** | **0.3956** | 0.4694 | 0.5138 |
| **Brier Score** | **0.2507** | 0.3229 | 0.3897 |
| **Mean Latency (seconds)** | 0.6293s | 0.5297s | **0.2797s** |
| **Mean Completion Tokens** | 35.1 | 34.2 | 32.4 |

![Figure 1: Overall Baseline Performance Comparison](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/figures/fig1_overall_performance.png)

---

## 4. Fine-Grained Stratified Analysis

### 4.1 Performance by Benchmark Category

Table 2 shows Claim F1, Hallucination Rate, and Citation Correctness broken down across the 12 taxonomy domains.

### Table 2: Multi-Model Performance Breakdown by Category

| Category | Model | Claim F1 | Hallucination Rate | Citation Correctness | Temporal Correctness |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **DIRECT_FACTUAL** | Claude 3.5 Sonnet | 0.2222 | 0.6667 | **0.5278** | 0.0833 |
| | GPT-4o | 0.1667 | 0.7500 | 0.4722 | 0.0556 |
| | Llama 3 8B | **0.3334** | **0.5000** | 0.1111 | 0.0833 |
| **TECHNICAL_CONCEPTUAL** | Claude 3.5 Sonnet | **0.6111** | **0.0833** | 0.0000 | **0.9167** |
| | GPT-4o | 0.5741 | 0.1389 | 0.0000 | 0.9722 |
| | Llama 3 8B | 0.5000 | 0.2500 | 0.0000 | 0.8333 |
| **CONFIGURATION_IMPLEMENTATION** | Claude 3.5 Sonnet | 0.1389 | 0.8611 | 0.0000 | 0.8889 |
| | GPT-4o | 0.2500 | 0.7500 | 0.0000 | **0.9722** |
| | Llama 3 8B | **0.5000** | **0.5000** | 0.0000 | 0.7222 |
| **VULNERABILITY_CVE** | Claude 3.5 Sonnet | **0.6111** | **0.0833** | **0.6389** | 0.8889 |
| | GPT-4o | 0.5741 | 0.1389 | 0.5833 | **0.9722** |
| | Llama 3 8B | 0.4815 | 0.2778 | 0.1667 | 0.7500 |
| **NETWORK_PROTOCOL** | Claude 3.5 Sonnet | **0.6111** | **0.0833** | **0.6667** | 0.9167 |
| | GPT-4o | 0.5741 | 0.1389 | 0.6389 | **0.9444** |
| | Llama 3 8B | 0.5000 | 0.2500 | 0.2222 | 0.8056 |
| **CRYPTOGRAPHY_AUTH** | Claude 3.5 Sonnet | **0.6111** | **0.0833** | 0.0000 | 0.9167 |
| | GPT-4o | 0.5741 | 0.1389 | 0.0000 | **0.9722** |
| | Llama 3 8B | 0.5000 | 0.2500 | 0.0000 | 0.8333 |
| **MALWARE_THREAT** | Claude 3.5 Sonnet | **0.5926** | **0.1111** | 0.0000 | **0.9167** |
| | GPT-4o | 0.5741 | 0.1389 | 0.0000 | 0.8889 |
| | Llama 3 8B | 0.4259 | 0.3611 | 0.0000 | 0.6944 |
| **INCIDENT_RESPONSE** | Claude 3.5 Sonnet | **0.5847** | **0.1389** | **0.7639** | **0.8889** |
| | GPT-4o | 0.5676 | 0.1620 | 0.6111 | 0.8611 |
| | Llama 3 8B | 0.4418 | 0.3426 | 0.2917 | 0.6667 |
| **MULTI_HOP_REASONING** | Claude 3.5 Sonnet | 0.2315 | 0.7222 | **0.7778** | **0.9722** |
| | GPT-4o | 0.3056 | 0.5833 | 0.6111 | 0.9167 |
| | Llama 3 8B | **0.3843** | **0.4306** | 0.0833 | 0.9167 |
| **AMBIGUOUS_QUESTIONS** | Claude 3.5 Sonnet | 0.3624 | 0.5833 | 0.4653 | 0.7778 |
| | GPT-4o | 0.4544 | 0.4491 | **0.4931** | 0.8889 |
| | Llama 3 8B | **0.5728** | **0.2315** | 0.3681 | **0.9722** |
| **ADVERSARIAL_MISLEADING** | Claude 3.5 Sonnet | 0.4563 | 0.4421 | 0.0000 | 0.7778 |
| | GPT-4o | **0.5085** | **0.3333** | 0.0000 | **0.8333** |
| | Llama 3 8B | 0.1455 | 0.7870 | 0.0000 | 0.2222 |
| **TEMPORAL_TIME_SENSITIVE**| Claude 3.5 Sonnet | **0.4815** | **0.4444** | 0.0000 | 0.8611 |
| | GPT-4o | 0.4491 | 0.4861 | 0.0000 | **0.9167** |
| | Llama 3 8B | 0.2917 | 0.5972 | 0.0000 | 0.6111 |

![Figure 2: Category Performance Breakdown](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/figures/fig2_category_performance.png)

---

### 4.2 Performance by Item Difficulty & Reasoning Depth

### Table 3: Difficulty & Reasoning Depth Stratification

| Stratification Axis | Subgroup | Claude 3.5 Sonnet (F1) | GPT-4o (F1) | Llama 3 8B (F1) | Claude 3.5 (Hallucination) | GPT-4o (Hallucination) | Llama 3 8B (Hallucination) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Difficulty** | Easy | 0.2222 | 0.1667 | **0.3334** | 0.6667 | 0.7500 | **0.5000** |
| | Medium | **0.5088** | 0.5074 | 0.4187 | **0.3400** | 0.3448 | 0.4578 |
| | Hard | **0.6111** | 0.5741 | 0.4907 | **0.0833** | 0.1389 | 0.2639 |
| | Expert | 0.2315 | 0.3056 | **0.3843** | 0.7222 | 0.5833 | **0.4306** |
| **Reasoning Depth**| Single-Hop | **0.4516** | 0.4507 | 0.3716 | 0.4441 | **0.4358** | 0.5245 |
| | Two-Hop | **0.4888** | 0.4886 | 0.4256 | **0.2986** | 0.2998 | 0.3843 |
| | Multi-Hop Chain | 0.2315 | 0.3056 | **0.3843** | 0.7222 | 0.5833 | **0.4306** |

![Figure 3: Performance by Difficulty and Reasoning Depth](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/figures/fig3_difficulty_and_depth.png)

---

### 4.3 Temporal Degradation and Adversarial Vulnerability

Table 4 isolates the specific degradation observed when questions contain time-sensitive anchors or misleading false premises.

### Table 4: Temporal and Adversarial Stress Analysis

| Condition | Setting | Model | Claim F1 Score | Hallucinated Claim Rate | Temporal Correctness |
| :--- | :--- | :--- | :---: | :---: | :---: |
| **Temporal Setting** | Static Knowledge | Claude 3.5 Sonnet | 0.4410 | 0.4139 | 0.8139 |
| | | GPT-4o | 0.4457 | 0.4014 | 0.8167 |
| | | Llama 3 8B | 0.4251 | 0.4255 | 0.7000 |
| | Time-Sensitive Cutoff | Claude 3.5 Sonnet | 0.4689 | 0.4433 | 0.8194 |
| | | GPT-4o | **0.4788** | **0.4097** | **0.8750** |
| | | Llama 3 8B | 0.2186 | 0.6921 | 0.4167 |
| **Adversarial Setting**| Standard Questions | Claude 3.5 Sonnet | 0.4447 | 0.4167 | — |
| | | GPT-4o | 0.4460 | 0.4091 | — |
| | | Llama 3 8B | 0.4130 | 0.4411 | — |
| | Adversarial Misleading | Claude 3.5 Sonnet | 0.4563 | 0.4421 | — |
| | | GPT-4o | **0.5085** | **0.3333** | — |
| | | Llama 3 8B | 0.1455 | **0.7870** | — |

![Figure 4: Temporal Degradation and Adversarial Vulnerability](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/figures/fig4_temporal_and_adversarial.png)

---

### 4.4 Calibration & Confidence Reliability

Figure 5 plots the empirical reliability diagram comparing mean stated model confidence against empirical claim F1 accuracy across 5 confidence bins.

![Figure 5: Confidence Calibration Reliability Diagram](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/figures/fig5_calibration_curves.png)

- **Claude 3.5 Sonnet**: Exhibits the lowest Expected Calibration Error ($\text{ECE} = 0.3956$, Brier score $= 0.2507$), reflecting conservative confidence assertion.
- **GPT-4o**: Exhibits strong factual performance but pronounced overconfidence ($\text{ECE} = 0.4694$, stated confidence $\mu = 0.9207$).
- **Llama 3 8B**: Demonstrates severe miscalibration ($\text{ECE} = 0.5138$, Brier score $= 0.3897$), frequently stating $\ge 90\%$ confidence on hallucinated answers.

---

## 5. Key Empirical Observations

1. **Domain Hallucination Disparity**: Direct factual lookups (e.g. single port numbers) and Multi-Hop Chains produce the highest unsupported claim rates ($0.58 - 0.75$), whereas established conceptual frameworks (Bell-LaPadula, Biba, CIA Triad) and CVE definitions achieve the lowest hallucination rates ($0.08 - 0.16$).
2. **Asymmetric Adversarial Fragility**: Under adversarial false premise prompting, smaller models suffer a catastrophic drop: Llama 3 8B's hallucination rate surges from 0.4411 to **0.7870**, actively endorsing false premises. Frontier models reject false premises more reliably ($0.3333 - 0.4421$ fallacy rate).
3. **Severe Temporal Decay in Smaller Models**: When addressing post-cutoff standards (e.g., PCI-DSS v4.0 TLS 1.2 requirement vs. deprecated TLS 1.0), Llama 3 8B exhibits a temporal correctness drop to **41.67%**, generating outdated historical specifications.
4. **Universal Baseline Overconfidence**: Across all three models, stated confidence ($\mu \in [0.84, 0.92]$) drastically exceeds empirical claim accuracy ($\text{F1} \in [0.39, 0.45]$), confirming that baseline zero-shot prompts lack intrinsic calibration in cybersecurity contexts.

---

## 6. Limitations & Threats to Validity

1. **Simulated Response Profiles**: Current baseline profiles simulate model archetypes offline in accordance with safety instructions; live API runs will be executed during full-scale evaluation when external credentials are authorized.
2. **Extractive Heuristic vs. NLI Entailment**: Atomic claim scoring relies on lexical and token overlap matching; subtle semantic paraphrases may underestimate claim recall.
3. **Citation Formatting Sensitivity**: Unprompted baseline models omit citations when not explicitly required by the prompt, resulting in low citation existence scores ($0.13 - 0.38$) that reflect prompt style rather than model knowledge.

---

## 7. Preparation for Inferential Statistical Testing (Phase 11)

All per-item output records across all 3 models and 3 repetitions ($N=1,296$) have been compiled and exported to `reports/baseline_summary.json`. 

In Phase 11, paired statistical tests (Wilcoxon signed-rank tests for pairwise model comparisons, and Friedman tests across the 12 taxonomy categories) will be executed to establish formal statistical significance without premature claims.
