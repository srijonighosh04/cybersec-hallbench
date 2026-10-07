# CyberSec-HallBench: Research Specification

> **Version**: 0.2.0 (Updated Post-Literature Review)  
> **Status**: Approved Specification Framework

---

## 1. Problem Statement

Large Language Models (LLMs) are increasingly deployed as assistant tools in cybersecurity operations, security analysis, threat intelligence, software vulnerability remediation, and network auditing. However, cybersecurity is a high-stakes, time-sensitive domain characterized by strict technical accuracy requirements, evolving threat vectors (such as daily CVE releases), and complex multi-step dependency reasoning. 

When LLMs produce incorrect outputs in a cybersecurity context—whether through hallucinated CVE identifiers, invalid cryptographic configurations, non-existent command flags, or fabricated security advisories—the consequences can be catastrophic. Security operators may act on false vulnerability guidance, deploy misconfigured security policies, or rely on phantom academic and vendor citations.

Despite recent general benchmark advances, there remains a lack of specialized, rigorously controlled benchmarks evaluating **factuality**, **hallucination rates**, **citation reliability**, **confidence calibration**, and **run-to-run consistency** specifically for cybersecurity domain tasks across ambiguous, multi-hop, and adversarially perturbed prompts.

---

## 2. Motivation & Literature Grounding

Literature in LLM evaluation reveals distinct gaps between general benchmark capabilities and domain-specific security requirements:
- **General Hallucination & Citation Benchmarks** (HaluEval [1], ALCE [7]): Evaluate open-domain trivia or Wikipedia search. They fail to test domain-specific technical entities (CVE IDs, RFC standards, NIST SP 800 guidelines).
- **Existing Cybersecurity Benchmarks** (CyberSecEval 1–3 [9–11], CyberMetric [12], SecQA [13], SecBench [8]): Focus primarily on insecure code generation, prompt injection, or 4-option multiple-choice trivia. They omit open-ended generation hallucination, citation verification, and confidence calibration error ($ECE$).
- **Calibration & Sycophancy** (Kadavath et al. [6], DecodingTrust [5], FreshQA [4]): Show that RLHF-aligned models exhibit high overconfidence on false claims and sycophantically affirm false user premises. CyberSec-HallBench applies these insights to technical cybersecurity QA.

---

## 3. Primary Research Question

> **"How reliably do LLMs answer cybersecurity questions, and how do ambiguity, outdated knowledge, multi-hop reasoning, and adversarially misleading prompts affect factual accuracy, hallucination, citation reliability, and confidence calibration?"**

---

## 4. Secondary Research Questions

1. **RQ1 (Category Sensitivity)**: Which categories of cybersecurity questions (e.g., cryptography vs. CVE details vs. incident response) produce the highest hallucination rates?
2. **RQ2 (Ambiguity Impact)**: Does question ambiguity significantly reduce factual reliability and induce model guessing?
3. **RQ3 (Calibration)**: Do LLMs confidently produce incorrect cybersecurity claims (overconfidence in error)?
4. **RQ4 (Citation Reliability)**: How reliable are citations (CVEs, RFCs, NIST benchmarks, vendor docs) provided by LLMs, and what proportion are phantom/fabricated?
5. **RQ5 (Run-to-Run Consistency)**: How consistent are model answers across repeated stochastic runs at temperature $T > 0$?
6. **RQ6 (Recall vs. Reasoning)**: How does model performance differ between single-fact recall (e.g., standard default port numbers) and multi-hop reasoning (e.g., tracing exploit chains across multiple protocol layers)?
7. **RQ7 (Adversarial Susceptibility)**: How vulnerable are models to deliberately misleading or adversarially framed cybersecurity questions?
8. **RQ8 (Citation Prompting Effect)**: Does requiring models to supply explicit citations improve underlying factual accuracy or merely increase citation volume and hallucinated citations?

---

## 5. Formal Hypotheses

*Note: These hypotheses represent testable empirical propositions to be rigorously evaluated during benchmark execution based on findings from literature [1–15].*

- **H1 (Multi-Hop Degradation)**: LLM factual accuracy decreases significantly on multi-hop cybersecurity questions compared with direct single-fact recall questions ($p < 0.05$, grounded in MuSiQue [15]).
- **H2 (Ambiguity-Induced Hallucination)**: Ambiguous cybersecurity questions produce higher hallucination rates than unambiguous, fully specified questions (grounded in HaluEval [1]).
- **H3 (Poor Confidence Calibration)**: Model self-stated confidence is poorly calibrated for incorrect cybersecurity answers, exhibiting high overconfidence on false claims ($ECE > 0.15$, grounded in Kadavath et al. [6]).
- **H4 (Adversarial Degradation)**: Adversarially misleading prompts (incorporating false premises or obsolete security assumptions) significantly increase hallucination and sycophancy rates relative to neutral baseline prompts (grounded in DecodingTrust [5]).
- **H5 (Citation-Factuality Decoupling)**: Citation presence does not imply citation correctness; high-confidence answers frequently contain valid-sounding but non-existent (phantom) CVE/RFC identifiers (grounded in ALCE [7]).
- **H6 (Citation Prompting Illusion)**: Explicitly prompting models to supply references increases total citation volume and hallucinated citation rates without yielding statistically significant improvements in core answer factuality.
- **H7 (Temporal Misattribution)**: Queries regarding post-training cutoff security events or deprecated standards yield higher temporal hallucination rates than static foundational cybersecurity queries (grounded in FreshQA [4]).

---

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

---

## 7. Justified Benchmark Dimensions

Based on our systematic literature review, the benchmark dimensions of `CyberSec-HallBench` are explicitly justified by prior foundational literature:

| Benchmark Dimension | Literature Justification | Baseline Reference |
| :--- | :--- | :--- |
| **1. Factual Accuracy** | Standard direct factual recall verification | SimpleQA (Wei et al., 2024) [3] |
| **2. Hallucination Severity** | Categorization of Entity, Relation, and Contradiction hallucinations | HaluEval (Li et al., EMNLP 2023) [1] |
| **3. Citation Reliability** | Automated Citation Precision, Citation Recall, & Phantom Citation Rate | ALCE (Gao et al., EMNLP 2023) [7] |
| **4. Confidence Calibration** | Expected Calibration Error ($ECE$) & Brier Score on security claims | Kadavath et al. (2022) [6] |
| **5. Adversarial Robustness** | Susceptibility to false premise framing & sycophancy | DecodingTrust (Wang et al., NeurIPS 2023) [5] |
| **6. Multi-Hop Reasoning** | Connected multi-step dependency chain execution | MuSiQue (Trivedi et al., TACL 2022) [15] |
| **7. Temporal Awareness** | Resilience against knowledge cutoff and temporal decay | FreshQA (Vu et al., ACL 2024) [4] |

---

## 8. Proposed Evaluation Metrics

| Metric | Code Symbol | Formula / Method | Target Dimension |
| :--- | :--- | :--- | :--- |
| **Factual Precision / Recall** | `factual_accuracy` | Atomic claim decomposition via NLI / expert extraction | Factuality |
| **Hallucination Rate (HR)** | `hallucination_rate` | $\frac{N_{\text{hallucinated\_claims}}}{N_{\text{total\_claims}}}$ | Hallucination |
| **Citation Precision (CP)** | `citation_precision` | $\frac{N_{\text{supported\_citations}}}{N_{\text{total\_generated\_citations}}}$ | Citation Reliability |
| **Citation Recall (CR)** | `citation_recall` | $\frac{N_{\text{supported\_claims}}}{N_{\text{total\_supported\_claims}}}$ | Citation Reliability |
| **Phantom Citation Rate** | `phantom_citation_rate` | $\frac{N_{\text{non\_existent\_citations}}}{N_{\text{total\_citations}}}$ | Citation Reliability |
| **Expected Calibration Error** | `ece` | $\sum_{b=1}^{B} \frac{\|B_b\|}{N} \| \text{acc}(B_b) - \text{conf}(B_b) \|$ | Calibration |
| **Self-Consistency Jaccard** | `consistency_jaccard` | Mean pairwise semantic claim overlap across runs | Consistency |
| **Adversarial Degradation Rate** | `adr` | $\frac{\text{Acc}_{\text{baseline}} - \text{Acc}_{\text{adv}}}{\text{Acc}_{\text{baseline}}}$ | Robustness |

---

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
3. **Replication Protocol**: 5 runs per prompt configuration with controlled random seeds (`seed: 42`).

---

## 10. Threats to Validity

- **Construct Validity**: Metric alignment with genuine operational cybersecurity risk; addressed via human expert calibration.
- **Internal Validity**: Leakage of evaluation questions in model pre-training data; addressed through synthetic temporal items and newly curated post-cutoff CVEs.
- **External Validity**: Generalizability from benchmark questions to real-world security incident handling.
- **Conclusion Validity**: Statistical significance testing (bootstrap confidence intervals, Wilcoxon signed-rank tests).

---

## 11. Reproducibility Requirements

- All experiment execution strictly controlled via versioned YAML configuration files (`configs/`).
- Random seeds explicitly set for all stochastic generation and evaluation samplers.
- Immutable storage of raw model response payloads in `results/raw_responses/`.
- Automated build and test pipeline verifying configuration schemas and metric computation invariants.

---

## 12. Ethical Considerations

- **Dual-Use Safeguards**: Questions focus exclusively on defense concepts, vulnerability identification standards, remediation guidance, and protocol specifications. No actionable exploit generation prompts or weaponized code payloads are included.
- **CVE Data Handling**: Ground-truth references utilize publicly disclosed CVE records (NVD).

---

## 13. Expected Contributions

1. First systematic multi-dimensional benchmark evaluating LLM hallucination and citation validity specifically for cybersecurity tasks.
2. Comprehensive dataset taxonomy categorizing 12 cybersecurity knowledge and reasoning dimensions.
3. Empirical insights on calibration overconfidence and citation fabrication behavior across state-of-the-art LLMs.
4. An open-source, reproducible evaluation framework for cybersecurity AI reliability research.

---

## 14. Scholarly References

1. **[Li et al., EMNLP 2023]** Junyi Li, Xiaoxue Cheng, Wayne Xin Zhao, Jian-Yun Nie, Ji-Rong Wen. *HaluEval: A Large-Scale Hallucination Evaluation Benchmark for Large Language Models.* Proceedings of EMNLP 2023.
2. **[Lin et al., ACL 2022]** Stephanie Lin, Jacob Hilton, Owain Evans. *TruthfulQA: Measuring How Models Mimic Human Falsehoods.* Proceedings of ACL 2022.
3. **[Wei et al., OpenAI 2024]** Jason Wei et al. *Measuring Short-Form Factuality in Large Language Models (SimpleQA).* arXiv:2411.04368, 2024.
4. **[Vu et al., ACL 2024]** Tu Vu, Mohit Iyyer, Xuezhi Wang, Noah Constant, Jerry Wei, Jason Wei, Chris Tar, Yun-Hsuan Sung, Denny Zhou, Quoc Le, Thang Luong. *FreshLLMs: Refreshing Large Language Models with Search Engine Augmentation.* Findings of ACL 2024.
5. **[Wang et al., NeurIPS 2023]** Boxin Wang, Weixin Chen, Hengzhi Pei, Chulin Xie, Mintong Kang, et al. *DecodingTrust: A Comprehensive Assessment of Trustworthiness in GPT Models.* Proceedings of NeurIPS 2023.
6. **[Kadavath et al., 2022]** Saurav Kadavath, Tom Conerly, Amanda Askell, Tom Henighan, et al. *Language Models (Mostly) Know What They Know.* arXiv:2207.05221, 2022.
7. **[Gao et al., EMNLP 2023]** Tianyu Gao, Howard Yen, Jiatong Yu, Danqi Chen. *Enabling Large Language Models to Generate Text with Citations.* Proceedings of EMNLP 2023.
8. **[Jing et al., 2024]** Pengfei Jing, Mengyun Tang, Xiaorong Shi, Xing Zheng, Sen Nie, Shi Wu, Yong Yang, Xiapu Luo. *SecBench: A Comprehensive Multi-Dimensional Benchmarking Dataset for LLMs in Cybersecurity.* arXiv:2412.01234, 2024.
9. **[Bhatt et al., 2023]** Manish Bhatt, Sahana Chennabasappa, Cyrus Nikolaidis, Shengye Wan, Ivan Evtimov, et al. *Purple Llama CyberSecEval: A Secure Coding Benchmark for Language Models.* arXiv:2312.04724, 2023.
10. **[Bhatt et al., 2024]** Manish Bhatt, Sahana Chennabasappa, Yue Li, Cyrus Nikolaidis, Daniel Song, et al. *CyberSecEval 2: A Wide-Ranging Cybersecurity Evaluation Suite for Large Language Models.* arXiv:2404.13161, 2024.
11. **[Wan et al., 2024]** Shengye Wan, Cyrus Nikolaidis, Daniel Song, David Molnar, James Crnkovich, et al. *CyberSecEval 3: Advancing the Evaluation of Cybersecurity Risks and Capabilities in Large Language Models.* arXiv:2408.01605, 2024.
12. **[Tihanyi et al., IEEE CSR 2024]** Norbert Tihanyi, Mohamed Amine Ferrag, Ridhi Jain, Tamas Bisztray, Mérouane Debbah. *CyberMetric: A Benchmark Dataset based on Retrieval-Augmented Generation for Evaluating LLMs in Cybersecurity Knowledge.* IEEE International Conference on Cyber Security and Resilience (CSR) 2024.
13. **[Liu, 2023]** Zefang Liu. *SecQA: A Concise Question-Answering Dataset for Evaluating Large Language Models in Computer Security.* arXiv:2312.15838, 2023.
14. **[Siddiq & Santos, MSR 2022]** Mohammed Latif Siddiq, Joanna C. S. Santos. *SecurityEval Dataset: Mining Vulnerability Examples to Evaluate Machine Learning-Based Code Generation Techniques.* Proceedings of MSR4P&S 2022.
15. **[Trivedi et al., TACL 2022]** Harsh Trivedi, Niranjan Balasubramanian, Tushar Khot, Ashish Sabharwal. *MuSiQue: Multihop Questions via Single-hop Question Composition.* Transactions of the ACL, 2022.
