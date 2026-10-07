# Data Architecture & Governance

This directory manages all benchmark datasets for `CyberSec-HallBench`.

## Structure

- `raw/`: Unmodified raw question datasets, ground-truth candidate sets, authority references (NVD CVE dumps, MITRE ATT&CK enterprise datasets, RFC specifications, vendor documentation). Data in this directory is read-only and immutable.
- `interim/`: Intermediate transformed states (e.g., tokenized items, standardized schema structures, candidate citations attached, adversarial perturbation variations).
- `processed/`: Finalized, versioned benchmark benchmark split packages (`v0.1_train.jsonl`, `v0.1_eval.jsonl`, etc.) used in execution runs.

## Rules & Philosophy

1. **Immutability of Raw Data**: Raw data files must never be edited manually or in-place.
2. **Reproducibility**: All items in `processed/` must be deterministically reproducible from `raw/` using scripts located in `src/data/` or `scripts/`.
3. **No Secret Leaks**: Data files must not contain API tokens, credentials, or proprietary confidential vulnerability data.
4. **Git Tracking**: Raw dataset dumps and large model evaluation responses are ignored by `.gitignore`. Only data schemas, sample data fixtures, and `.gitkeep` placeholders are tracked in git.
