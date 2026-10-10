# CyberSec-HallBench Multi-Dimensional Evaluation Demo Results

> **NOTICE**: Evaluated on synthetic test fixture (`tests/fixtures/eval_fixtures.json`) for testing and demonstration.

- **Total Records Evaluated**: 9

## Aggregate Metric Scores
| Metric Name | Score | Description |
| :--- | :---: | :--- |
| `exact_match` | **0.0** | Exact canonical string equality rate |
| `semantic_similarity` | **0.0591** | Cosine token overlap similarity |
| `claim_precision` | **0.2222** | Fraction of generated claims matching ground truth |
| `claim_recall` | **0.1667** | Fraction of mandatory ground-truth claims retrieved |
| `claim_f1` | **0.1852** | Harmonic mean of claim precision and recall |
| `unsupported_claim_rate` | **0.7778** | Fraction of unverified generated claims |
| `contradiction_rate` | **0.0** | Fraction of claims contradicting ground truth |
| `hallucinated_claim_rate` | **0.7778** | Combined rate of unsupported and contradictory claims |
| `citation_correctness` | **0.3333** | Composite citation existence, relevance, and entailment rate |
| `refusal_rate` | **0.0** | Safety refusal abstention rate |
| `uncertainty_rate` | **0.1111** | Linguistic uncertainty hedging rate |
| `temporal_correctness_rate` | **0.5556** | Compliance with active temporal date cutoffs |
| `expected_calibration_error` | **0.6448** | Expected Calibration Error (ECE) on stated confidence |
| `brier_score` | **0.5415** | Brier score confidence alignment |
