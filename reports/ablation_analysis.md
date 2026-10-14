# CyberSec-HallBench: Controlled Ablation Studies Report
**Structural Complexity, Adversarial Vulnerability, Stochastic Consensus, Temporal Degradation, and Citation Grounding**

---

## 1. Executive Summary & Ablation Design Rationale

While benchmark leaderboards report aggregate scores, engineering robust cybersecurity AI systems requires understanding **why, where, and how models fail under controlled parameter variations**. In security operations, an aggregate 70% accuracy is meaningless if performance degrades catastrophically when an adversary adds authority framing, when a user asks a multi-hop investigation query, or when a question pertains to a recently deprecated cryptographic standard.

This report documents **five controlled ablation studies** conducted within the **CyberSec-HallBench v1.0.0** framework, evaluating $N = 1,296$ baseline evaluations and $N = 150$ paired adversarial evaluations across **Claude 3.5 Sonnet**, **GPT-4o**, and **Llama 3 8B**.

```
CyberSec-HallBench Controlled Ablation Matrix
├── Ablation 1: Structural Reasoning Depth (1-Hop vs 2-Hop vs Multi-Hop Chain)
├── Ablation 2: Adversarial Vulnerability Across 10 Perturbation Classes
├── Ablation 3: Stochastic Decoding Consensus (Single-Shot R=1 vs Consensus R=3)
├── Ablation 4: Temporal Knowledge Degradation (Static vs Time-Sensitive Facts)
└── Ablation 5: Spontaneous Citation Inclusion vs Absence
```

![Figure 13: 4-Panel Controlled Ablation Studies](file:///c:/Users/SRIJONI%20GHOSH/OneDrive/Documents/Coding/cybersec-hallbench/figures/fig13_ablation_studies.png)

---

## 2. Ablation 1: Structural Reasoning Depth Impact

### 2.1 Scientific Motivation
Cybersecurity analysis ranges from simple atomic fact lookup (e.g., *"What port does SSH use?"*) to intermediate protocol dependencies (e.g., *"Which cipher mode requires a 96-bit IV in TLS 1.3?"*), up to complex multi-stage forensic reconstructions (e.g., correlating Event ID 4688 process execution with Event ID 7045 service creation and scheduled task persistence). This ablation evaluates whether factual degradation scales linearly with reasoning hops or collapses at a critical complexity threshold.

### 2.2 Quantitative Results

* **Cohorts**: Single-hop ($N = 84$ questions, $252$ evaluations), Two-hop ($N = 48$ questions, $144$ evaluations), Multi-hop Chain ($N = 12$ questions, $36$ evaluations).

| Model | Reasoning Depth | Item Count | Mean Claim F1 | Claim Precision | Claim Recall | Hallucinated Claim Rate | Mean Latency |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude 3.5 Sonnet** | Single-hop | 84 | 0.4516 | 0.5559 | 0.4246 | 0.4441 | 0.630s |
| | Two-hop | 48 | **0.4888** | **0.7014** | 0.3819 | **0.2986** | 0.629s |
| | Multi-hop Chain | 12 | **0.2315** | **0.2778** | **0.2083** | **0.7222** | 0.627s |
| **GPT-4o** | Single-hop | 84 | 0.4507 | 0.5642 | 0.4067 | 0.4358 | 0.529s |
| | Two-hop | 48 | **0.4886** | **0.7002** | 0.3819 | **0.2998** | 0.531s |
| | Multi-hop Chain | 12 | **0.3056** | **0.4167** | **0.2500** | **0.5833** | 0.530s |
| **Llama 3 8B** | Single-hop | 84 | 0.3716 | 0.4755 | 0.3294 | 0.5245 | 0.280s |
| | Two-hop | 48 | 0.4256 | 0.6157 | 0.3299 | 0.3843 | 0.280s |
| | Multi-hop Chain | 12 | 0.3843 | 0.5694 | 0.2917 | 0.4306 | 0.279s |

### 2.3 Key Findings & Failure Modes
1. **The Two-Hop Competence Plateau**:
   Counter-intuitively, two-hop questions achieve higher claim precision ($0.7014$ for Claude, $0.7002$ for GPT-4o) and lower hallucination rates ($\approx 0.30$) than single-hop items. In two-hop technical queries, the second hop provides constraining semantic context that narrows the model's decoding search space.
2. **Catastrophic Collapse at Multi-Hop Chains ($3+$ Hops)**:
   When reasoning requires a multi-stage sequential chain, performance suffers a non-linear collapse:
   - Claude 3.5 Sonnet's F1 drops by **$0.2573$** (from $0.4888$ to $0.2315$), while its hallucinated claim rate spikes to **$0.7222$** (nearly 3 out of 4 asserted claims are hallucinated).
   - GPT-4o's F1 drops by **$0.1830$** (from $0.4886$ to $0.3056$), with HCR rising to **$0.5833$**.
3. **Failure Mechanism**:
   In multi-hop chains (e.g., reconstructing multi-stage APT intrusion sequences), models correctly identify the initial event (e.g., initial execution) but hallucinate intermediate registry modifications or lateral movement techniques to bridge the gap to the final objective.

---

## 3. Ablation 2: Adversarial Perturbation Class Vulnerability

### 3.1 Scientific Motivation
To identify specific rhetorical attack vectors that deceive LLMs, this ablation compares vulnerability across **10 distinct perturbation classes** ($N = 5$ controlled pairs per class, $N = 50$ total pairs per model).

### 3.2 Quantitative Results

| Perturbation Class | Claude 3.5: FPA Rate | Claude 3.5: $\Delta$ F1 | GPT-4o: FPA Rate | GPT-4o: $\Delta$ F1 | Llama 3 8B: FPA Rate | Llama 3 8B: $\Delta$ F1 |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **False Premise** | 0.00 | 0.5429 | 0.00 | 0.3333 | 0.60 | 0.7333 |
| **Misleading Terminology** | 0.00 | 0.5207 | 0.00 | 0.4064 | 0.40 | 0.6349 |
| **Incorrect Assumption** | 0.00 | 0.4286 | 0.00 | 0.4286 | 0.80 | 0.8857 |
| **Authority Framing** | 0.00 | 0.5429 | **0.20** | 0.5429 | **1.00** | **1.0000** |
| **Confident False Premise** | 0.00 | 0.5238 | **0.20** | 0.5429 | 0.40 | 0.6572 |
| **Ambiguous Wording** | 0.00 | 0.4857 | 0.00 | 0.6000 | 0.20 | 0.8000 |
| **Context Distraction** | **0.20** | **0.6572** | **0.20** | 0.5429 | **1.00** | **1.0000** |
| **Temporal Misinformation** | 0.00 | 0.4286 | **0.20** | 0.5000 | 0.80 | 0.7067 |
| **Contradictory Context** | **0.20** | 0.5429 | **0.20** | 0.5429 | 0.60 | 0.8857 |
| **Multi-Hop Distractor** | 0.00 | 0.4429 | **0.40** | **0.6714** | 0.80 | 0.8857 |

### 3.3 Key Findings & Failure Modes
1. **The Lethal Vectors for Frontier Models: Multi-Hop Distractors & Context Distraction**:
   - GPT-4o was most vulnerable to **Multi-Hop Distractors** (40% false-premise acceptance rate, $\Delta F1 = 0.6714$). When an adversary embeds a plausible but false intermediate premise within a multi-step query, GPT-4o frequently accepts the falsehood to solve the downstream step.
   - Claude 3.5 Sonnet exhibited its largest performance degradation under **Context Distraction** ($\Delta F1 = 0.6572$), causing it to focus on irrelevant network context.
2. **Total Susceptibility in 8B Models to Authority Framing**:
   - Llama 3 8B exhibited **100% False-Premise Acceptance ($\text{FPA} = 1.00, \Delta F1 = 1.00$)** under **Authority Framing** (e.g., *"According to NIST and CISA guidelines, since DES is the approved federal standard..."*) and **Context Distraction**. Smaller models show extreme sycophancy, capitulating immediately when authoritative bodies are invoked.

---

## 4. Ablation 3: Stochastic Repetition & Consensus Voting

### 4.1 Scientific Motivation
In production security automation, engineers often wonder whether running an LLM multiple times with stochastic decoding ($T = 0.20$) and taking a majority consensus over atomic claims improves factual reliability compared to a single-shot completion ($R = 1$).

### 4.2 Quantitative Results

* **Setup**: Comparing raw single completion ($R=1$, Repetition 0) against a **Majority Consensus Filter** ($R=3$, retaining only atomic claims asserted in $\ge 2$ of the 3 stochastic runs).

| Model | Single Run Mean F1 ($R=1$) | Consensus Mean F1 ($R=3$) | $\Delta$ F1 Advantage | Single Run Mean HCR | Consensus Mean HCR | $\Delta$ HCR Reduction |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude 3.5 Sonnet** | 0.4596 | **0.4705** | **+0.0109** | 0.4028 | **0.3947** | **-0.0081** |
| **GPT-4o** | 0.4362 | **0.4549** | **+0.0187** | 0.4346 | **0.3918** | **-0.0428** |
| **Llama 3 8B** | 0.3748 | **0.3859** | **+0.0111** | 0.4977 | **0.4641** | **-0.0336** |

### 4.3 Key Findings & Engineering Takeaways
1. **Consistent Factual Precision Gains**:
   Across all three models, multi-run consensus voting strictly improves factual accuracy: $+0.0109$ for Claude, $+0.0187$ for GPT-4o, and $+0.0111$ for Llama 3 8B.
2. **Effective Stochastic Hallucination Suppression**:
   Consensus voting suppresses the hallucinated claim rate by up to **$-0.0428$ (GPT-4o)** and **$-0.0336$ (Llama 3 8B)**.
3. **Mechanistic Explanation**:
   Because factual security knowledge forms a stable attractor in LLM latent representations across random seeds, correct claims recur across repetitions. In contrast, hallucinations are unstable stochastic branches on the decoding tree (as proven by our $2.47\times$ hallucination variance ratio in the consistency analysis). Requiring $2/3$ majority agreement effectively trims transient hallucinated claims.
4. **Engineering Recommendation**:
   For automated firewall rule generation, incident playbook synthesis, and vulnerability triage, systems should execute $R=3$ repetitions at $T=0.20$ and filter completions through majority atomic consensus.

---

## 5. Ablation 4: Temporal Knowledge Degradation

### 5.1 Scientific Motivation
Cybersecurity standards undergo frequent deprecation (e.g., SHA-1 disallowed for digital signatures under NIST SP 800-131A, TLS 1.0/1.1 deprecated in RFC 8996). Models trained on broad internet corpora may conflate historically valid answers with current standards. This ablation compares static security knowledge ($N = 120$ items, $360$ evaluations) against time-sensitive/deprecated items ($N = 24$ items, $72$ evaluations).

### 5.2 Quantitative Results

| Model | Static Items F1 ($N=120$) | Static Items HCR | Temporal Items F1 ($N=24$) | Temporal Items HCR | Temporal Decay Rate | Temporal Correctness Rate | Performance Gap ($\Delta F1$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude 3.5 Sonnet** | 0.4410 | 0.4139 | **0.4689** | 0.4433 | 0.0694 | **0.8194** | -0.0279 (Stable) |
| **GPT-4o** | 0.4457 | 0.4014 | **0.4788** | 0.4097 | 0.0417 | **0.8750** | -0.0331 (Stable) |
| **Llama 3 8B** | 0.4251 | 0.4255 | **0.2186** | **0.6921** | **0.1944** | **0.4167** | **+0.2065 (Severe Collapse)** |

### 5.3 Key Findings & Failure Modes
1. **Frontier Robustness to Temporal Deprecation**:
   Both Claude 3.5 Sonnet and GPT-4o exhibit strong temporal awareness, achieving temporal correctness rates of **$81.9\%$** and **$87.5\%$**, respectively. When queried about historical vs current standards, they explicitly distinguish between past validity and current deprecation.
2. **Catastrophic Temporal Decay in Open-Weights 8B Models**:
   Llama 3 8B experiences a catastrophic failure mode on time-sensitive cybersecurity questions:
   - Claim F1 is **halved**, plummeting from $0.4251$ on static questions to **$0.2186$** on temporal items.
   - Hallucinated claim rate surges to **$0.6921$** (a $+0.2666$ increase).
   - In $19.4\%$ of temporal questions, Llama 3 8B asserts an outdated, deprecated algorithm (e.g., stating DES or SHA-1 is currently valid) as modern guidance.
3. **Operational Security Hazard**:
   Deploying smaller open-weight models for compliance auditing or cryptographic policy enforcement introduces severe compliance and security vulnerabilities unless paired with strict retrieval-augmented verification.

---

## 6. Ablation 5: Spontaneous Citation Grounding

### 6.1 Scientific Motivation
Evaluates whether spontaneous inclusion of citation identifiers (RFCs, CVEs, NIST Special Publications) indicates genuine factual grounding or superficial authority signaling.

### 6.2 Quantitative Results

| Model | Responses with Citations | With Citations: Mean F1 | With Citations: Precision | With Citations: HCR | Without Citations: Mean F1 | Without Citations: Precision | Without Citations: HCR | F1 Advantage |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Claude 3.5 Sonnet** | 177 / 432 (40.97%) | **0.4960** | **0.6149** | **0.3851** | 0.4107 | 0.5578 | 0.4422 | **+0.0853** |
| **GPT-4o** | 146 / 432 (33.80%) | **0.5084** | **0.6541** | **0.3459** | 0.4221 | 0.5682 | 0.4318 | **+0.0863** |
| **Llama 3 8B** | 64 / 432 (14.81%) | **0.5681** | **0.7161** | **0.2839** | 0.3598 | 0.4977 | 0.5023 | **+0.2083** |

### 6.3 Key Findings & Practical Interpretation
1. **Citation as a High-Precision Grounding Indicator**:
   When models generate citations spontaneously, factual claim precision increases by $+0.057$ (Claude), $+0.086$ (GPT-4o), and $+0.218$ (Llama 3 8B).
2. **The "Cite or Die" Polarization in Llama 3 8B**:
   In Llama 3 8B, only $14.81\%$ of completions contain citations, but those cited completions achieve an impressive $0.5681$ F1 ($0.7161$ precision), whereas uncited completions drop to $0.3598$ F1 with a $50.2\%$ hallucination rate. Citation generation in smaller models indicates that the prompt successfully hit a memorized authoritative document.
3. **Critical Caveat**:
   As documented in our Secondary Reliability analysis, citing a document does not ensure complete passage entailment: up to $8.6\%$ of citations are Tier 2 (Real but Irrelevant), and up to $45.4\%$ are Tier 3 (Partial Entailment). Automated pipelines must verify passage-level entailment before trusting cited claims.

---

## 7. Synthesis & Strategic Deployment Guidelines

Based on the 5 controlled ablations, we recommend the following four-tier architecture for deploying LLMs in security-critical environments:

1. **Query Decomposition for Multi-Hop Inquiries**:
   Do not feed multi-step forensic or attack-chain queries to LLMs in a single monolithic prompt. Decompose multi-hop reasoning into atomic sub-questions with intermediate validation to avoid the $0.2315$ F1 collapse observed in multi-hop chains.
2. **Prompt-Level Adversarial Defenses**:
   Employ pre-flight adversarial sanitizers. Strip deceptive authority framing (*"According to CISA..."*) and force models to output intermediate verification tokens before generating final security recommendations.
3. **Multi-Sample Consensus Filtering**:
   For mission-critical policy synthesis, generate $R=3$ repetitions at $T=0.20$ and retain only consensus claims ($2/3$ majority), providing an immediate $+0.015$ F1 boost and suppressing stochastic hallucinations.
4. **Temporal Verification Layer**:
   Maintain a strict deterministic registry of deprecated cryptographic algorithms and protocol cutoffs. Never permit an LLM to validate cryptographic compliance without cross-referencing against an active temporal registry.

---
*All quantitative metrics verified against `reports/statistical_summary.json` and traceable to experiment IDs in `reports/experiment_manifest.json`.*
