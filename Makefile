# CyberSec-HallBench Makefile
# Reproducibility tasks for Unix / Linux / macOS environments.
# On Windows, you can also run: python scripts/reproduce.py --task <target>

.PHONY: all setup validate evaluate analyze figures test clean help

PYTHON ?= python

help:
	@echo "CyberSec-HallBench Reproduction Commands:"
	@echo "  make setup     - Verify environment and dependencies"
	@echo "  make validate  - Validate benchmark dataset against JSON schema"
	@echo "  make evaluate  - Run evaluation framework and dry-run experiment checks"
	@echo "  make analyze   - Run baseline, adversarial, reliability, and statistical analyses"
	@echo "  make figures   - Re-generate all 13 publication figures"
	@echo "  make test      - Run full pytest test suite (70 tests)"
	@echo "  make all       - Run complete end-to-end reproducibility pipeline"

setup:
	$(PYTHON) scripts/verify_environment.py

validate:
	$(PYTHON) scripts/validate_dataset.py --input data/processed/dev.jsonl
	$(PYTHON) scripts/validate_dataset.py --input data/processed/cybersec_hallbench_v1.json --threshold 0.95

evaluate:
	$(PYTHON) scripts/run_evaluation_demo.py
	$(PYTHON) -m src.experiments.run --config configs/experiments/baseline.yaml --dry-run

analyze:
	$(PYTHON) -m src.analysis.baseline_analysis
	$(PYTHON) -m src.analysis.adversarial_analysis
	$(PYTHON) -m src.analysis.reliability_analysis
	$(PYTHON) -m src.analysis.statistical_analysis

figures: analyze
	@echo "Figures regenerated in figures/ and reports/figures/"

test:
	$(PYTHON) -m pytest tests/

all: setup validate evaluate analyze figures test
	@echo "All CyberSec-HallBench reproducibility stages completed successfully."
