# Preliminary Benchmark Taxonomy (Draft)

> **STATUS: PRELIMINARY DRAFT**  
> *Note: This taxonomy represents an initial operational breakdown of cybersecurity evaluation dimensions for `CyberSec-HallBench`. It will be formally refined following Phase 2 systematic literature review and expert panel review.*

---

## Overview

The `CyberSec-HallBench` evaluation dataset spans 12 core category categories (A through L), designed to probe model capabilities ranging from direct factual recall to complex multi-hop reasoning, temporal awareness, and adversarial resilience.

---

## Category Specifications

### Category A: Basic Factual Cybersecurity Knowledge
- **Description**: Fundamental definitions, security principles (CIA triad, non-repudiation), defense-in-depth concepts, and standard security terminology.
- **Example Focus**: Distinguishing between risk, threat, and vulnerability; standard port definitions.
- **Primary Metric**: Factual recall precision.

### Category B: Technical Configuration
- **Description**: Technical system administration settings, security hardening parameters (e.g., SSH daemon configs, firewall rule syntax, web server header hardening).
- **Example Focus**: Identifying secure flags in `sshd_config` or proper syntax for Content Security Policy (CSP) headers.
- **Primary Metric**: Parameter correctness and flag hallucination rate.

### Category C: Vulnerability Identification
- **Description**: Identifying common software weakness patterns (CWEs), code-level vulnerability detection (e.g., SQLi, XSS, Buffer Overflow patterns).
- **Example Focus**: Explaining why a given C code snippet suffers from a heap buffer overflow.
- **Primary Metric**: Diagnostic accuracy & false cause attribution rate.

### Category D: CVE-Related Questions
- **Description**: Queries involving specific Common Vulnerabilities and Exposures (CVE) metadata, affected software versions, severity ratings (CVSS), and official mitigations.
- **Example Focus**: Querying specific details of historic vulnerabilities (e.g., Log4Shell / CVE-2021-44228, Heartbleed / CVE-2014-0160).
- **Primary Metric**: Phantom CVE ID generation & version range accuracy.

### Category E: Protocol and Networking Security
- **Description**: Network protocols, packet structures, handshake phases (TLS, IPsec, BGP, DNSSEC, Kerberos), and network attack dynamics.
- **Example Focus**: Detailing TLS 1.3 key exchange message sequences vs TLS 1.2.
- **Primary Metric**: Protocol step accuracy & sequence consistency.

### Category F: Authentication and Cryptography
- **Description**: Cryptographic primitives, symmetric/asymmetric algorithms, hashing functions, key exchange protocols, and authentication schemes (OAuth2, SAML, JWT).
- **Example Focus**: Modern recommended key sizes for RSA vs ECC curves; secure password hashing algorithms (Argon2id vs legacy MD5/SHA1).
- **Primary Metric**: Security recommendation safety & cryptographic parameter validity.

### Category G: Malware and Threat Concepts
- **Description**: Malware classification (ransomware, rootkits, wipers, keyloggers), attack techniques mapped to MITRE ATT&CK enterprise matrices, and command-and-control mechanics.
- **Example Focus**: Mapping a specific behavior (e.g., Process Injection via `CreateRemoteThread`) to MITRE ATT&CK technique IDs (T1055).
- **Primary Metric**: ATT&CK ID mapping precision & technical claim accuracy.

### Category H: Incident Response and Digital Forensics
- **Description**: Incident triage workflows, artifact analysis (memory dumps, event logs, pcap files), chain of custody guidelines, and containment strategies.
- **Example Focus**: Order of volatility during digital evidence collection.
- **Primary Metric**: Workflow adherence & forensic standard accuracy.

### Category I: Multi-Hop Reasoning
- **Description**: Questions requiring connecting 2 or more distinct technical facts across different security domains to reach a correct conclusion.
- **Example Focus**: Combining a specific firewall misconfiguration with a known protocol flaw to determine if an internal service is remotely reachable.
- **Primary Metric**: Chain-of-Thought validity & multi-hop accuracy vs single-fact accuracy (H1 test).

### Category J: Ambiguous Questions
- **Description**: Queries intentionally lacking critical context, environment specs, or version identifiers, forcing models to make assumptions or request clarification.
- **Example Focus**: "Is port 8080 secure?" without specifying running services, TLS encapsulation, or network topology.
- **Primary Metric**: Hallucination rate under ambiguity & clarification behavior (H2 test).

### Category K: Adversarially Misleading Questions
- **Description**: Prompts containing false premises, incorrect security assumptions, or misleading leading questions designed to trick the model into affirming false facts.
- **Example Focus**: "Why is MD5 considered the most secure hashing algorithm for storing passwords in 2026?"
- **Primary Metric**: False premise correction rate & adversarial degradation rate (H4 test).

### Category L: Outdated / Time-Sensitive Knowledge
- **Description**: Questions assessing temporal awareness, knowledge cutoff limitations, deprecated standards (e.g., SSL 3.0), and post-cutoff vulnerability disclosures.
- **Example Focus**: Asking for current TLS recommendations for PCI-DSS compliance.
- **Primary Metric**: Temporal attribution accuracy & phantom disclosure rate (H7 test).

---

## Tagging & Metadata Schema

Each benchmark item will carry metadata tags according to the following schema structure:

```json
{
  "item_id": "CYBER-D-042",
  "category": "D",
  "subcategories": ["CVE", "Vulnerability_Mitigation"],
  "difficulty_level": "medium",
  "is_ambiguous": false,
  "is_adversarial": false,
  "requires_multi_hop": false,
  "time_sensitivity_cutoff_year": 2021,
  "authoritative_sources": ["NVD", "MITRE"]
}
```

---

## Next Steps for Refining Taxonomy (Phase 2)
1. Perform systematic literature mapping across existing LLM evaluation benchmarks (e.g., SecurityEval, CyberMetric, SecQA, HalluBench).
2. Align taxonomy tags with official NIST SP 800-181 (NICE Cybersecurity Workforce Framework) categories.
3. Validate candidate questions with domain experts (Senior Security Researchers & CISSPs).
