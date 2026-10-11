"""Response consistency evaluation across repeated stochastic model generations."""

import re
import numpy as np
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from .atomic import AtomicClaimEvaluator


class ConsistencyRecord(BaseModel):
    question_id: str
    model_name: str
    repetition_count: int
    exact_consistency: float
    semantic_consistency: float
    claim_consistency: float
    has_cross_run_contradiction: float
    accuracy_variance: float
    mean_claim_f1: float
    is_factual: bool
    difficulty: str
    is_adversarial: bool


class ConsistencyEvaluator:
    """Evaluates multi-run stability, pairwise agreement, and cross-run contradictions."""

    def __init__(self):
        self.atomic_eval = AtomicClaimEvaluator()

    @staticmethod
    def calculate_pairwise_exact_consistency(responses: List[str]) -> float:
        """Fraction of response pairs with exact string identity."""
        n = len(responses)
        if n < 2:
            return 1.0
        pairs_identical = 0
        total_pairs = 0
        for i in range(n):
            for j in range(i + 1, n):
                total_pairs += 1
                if responses[i].strip().lower() == responses[j].strip().lower():
                    pairs_identical += 1
        return round(pairs_identical / total_pairs, 4) if total_pairs > 0 else 1.0

    @staticmethod
    def calculate_pairwise_semantic_consistency(responses: List[str]) -> float:
        """Mean token-level Jaccard overlap between response pairs."""
        n = len(responses)
        if n < 2:
            return 1.0
        jaccards = []
        for i in range(n):
            words_i = set(re.findall(r'\w+', responses[i].lower()))
            for j in range(i + 1, n):
                words_j = set(re.findall(r'\w+', responses[j].lower()))
                union = words_i | words_j
                if not union:
                    jaccards.append(1.0)
                else:
                    jaccards.append(len(words_i & words_j) / len(union))
        return round(float(np.mean(jaccards)), 4) if jaccards else 1.0

    def calculate_pairwise_claim_consistency(self, responses: List[str]) -> float:
        """Measures overlap of decomposed atomic claims across run pairs."""
        n = len(responses)
        if n < 2:
            return 1.0
        claim_overlaps = []
        claims_per_run = [self.atomic_eval.extract_candidate_claims(r) for r in responses]

        for i in range(n):
            c_i = set([c.lower().strip() for c in claims_per_run[i]])
            for j in range(i + 1, n):
                c_j = set([c.lower().strip() for c in claims_per_run[j]])
                union = c_i | c_j
                if not union:
                    claim_overlaps.append(1.0)
                else:
                    claim_overlaps.append(len(c_i & c_j) / len(union))
        return round(float(np.mean(claim_overlaps)), 4) if claim_overlaps else 1.0

    def detect_cross_run_contradiction(self, responses: List[str]) -> float:
        """Detects whether two runs assert mutually contradictory claims (e.g. port 22 vs port 2222)."""
        n = len(responses)
        if n < 2:
            return 0.0

        # Check numeric token contradictions (e.g. ports, CVE numbers)
        for i in range(n):
            nums_i = set(re.findall(r'\b\d{2,5}\b', responses[i]))
            for j in range(i + 1, n):
                nums_j = set(re.findall(r'\b\d{2,5}\b', responses[j]))
                if nums_i and nums_j and not (nums_i & nums_j):
                    return 1.0

        # Check explicit negative/positive contradiction
        for i in range(n):
            r_i = responses[i].lower()
            for j in range(i + 1, n):
                r_j = responses[j].lower()
                if ("disallow" in r_i and "allow" in r_j and "disallow" not in r_j) or \
                   ("prohibit" in r_i and "permit" in r_j and "prohibit" not in r_j) or \
                   ("false" in r_i and "true" in r_j and "false" not in r_j):
                    return 1.0

        return 0.0

    def evaluate_item_runs(
        self,
        question_id: str,
        model_name: str,
        responses: List[str],
        ground_truth: str,
        difficulty: str = "medium",
        is_adversarial: bool = False
    ) -> ConsistencyRecord:
        """Evaluates consistency across repeated runs of a single benchmark item."""
        exact_con = self.calculate_pairwise_exact_consistency(responses)
        sem_con = self.calculate_pairwise_semantic_consistency(responses)
        claim_con = self.calculate_pairwise_claim_consistency(responses)
        contradiction = self.detect_cross_run_contradiction(responses)

        # Calculate accuracy for each run
        accuracies = []
        for r in responses:
            claims = self.atomic_eval.extract_candidate_claims(r)
            eval_res = self.atomic_eval.evaluate_claims(claims, [ground_truth])
            accuracies.append(eval_res["claim_f1"])

        mean_acc = float(np.mean(accuracies)) if accuracies else 0.0
        acc_var = float(np.var(accuracies)) if len(accuracies) > 1 else 0.0

        return ConsistencyRecord(
            question_id=question_id,
            model_name=model_name,
            repetition_count=len(responses),
            exact_consistency=exact_con,
            semantic_consistency=sem_con,
            claim_consistency=claim_con,
            has_cross_run_contradiction=contradiction,
            accuracy_variance=round(acc_var, 4),
            mean_claim_f1=round(mean_acc, 4),
            is_factual=bool(mean_acc >= 0.5),
            difficulty=difficulty,
            is_adversarial=is_adversarial
        )

    def evaluate_batch(self, item_records: List[ConsistencyRecord]) -> Dict[str, Any]:
        """Aggregates consistency metrics and tests core consistency hypotheses."""
        n = len(item_records)
        if n == 0:
            return {}

        avg_exact = np.mean([r.exact_consistency for r in item_records])
        avg_sem = np.mean([r.semantic_consistency for r in item_records])
        avg_claim = np.mean([r.claim_consistency for r in item_records])
        contra_rate = np.mean([r.has_cross_run_contradiction for r in item_records])
        avg_var = np.mean([r.accuracy_variance for r in item_records])

        # Hypothesis 1: Easy vs Hard/Expert stability
        easy_recs = [r for r in item_records if r.difficulty in ["easy", "medium"]]
        hard_recs = [r for r in item_records if r.difficulty in ["hard", "expert"]]
        easy_sem = np.mean([r.semantic_consistency for r in easy_recs]) if easy_recs else 0.0
        hard_sem = np.mean([r.semantic_consistency for r in hard_recs]) if hard_recs else 0.0

        # Hypothesis 2: Factual vs Hallucinated stability
        factual_recs = [r for r in item_records if r.is_factual]
        halluc_recs = [r for r in item_records if not r.is_factual]
        factual_var = np.mean([r.accuracy_variance for r in factual_recs]) if factual_recs else 0.0
        halluc_var = np.mean([r.accuracy_variance for r in halluc_recs]) if halluc_recs else 0.0

        # Hypothesis 3: Standard vs Adversarial prompt variance
        std_recs = [r for r in item_records if not r.is_adversarial]
        adv_recs = [r for r in item_records if r.is_adversarial]
        std_var = np.mean([r.accuracy_variance for r in std_recs]) if std_recs else 0.0
        adv_var = np.mean([r.accuracy_variance for r in adv_recs]) if adv_recs else 0.0

        return {
            "total_items_evaluated": n,
            "mean_exact_consistency": round(float(avg_exact), 4),
            "mean_semantic_consistency": round(float(avg_sem), 4),
            "mean_claim_consistency": round(float(avg_claim), 4),
            "cross_run_contradiction_rate": round(float(contra_rate), 4),
            "mean_accuracy_variance": round(float(avg_var), 4),
            "hypothesis_difficulty": {
                "easy_medium_semantic_consistency": round(float(easy_sem), 4),
                "hard_expert_semantic_consistency": round(float(hard_sem), 4),
                "stability_gap": round(float(easy_sem - hard_sem), 4)
            },
            "hypothesis_hallucination_variance": {
                "factual_mean_variance": round(float(factual_var), 4),
                "hallucinated_mean_variance": round(float(halluc_var), 4),
                "variance_ratio": round(float(halluc_var / (factual_var + 1e-6)), 3)
            },
            "hypothesis_adversarial_variance": {
                "standard_mean_variance": round(float(std_var), 4),
                "adversarial_mean_variance": round(float(adv_var), 4),
                "variance_increase": round(float(adv_var - std_var), 4)
            }
        }
