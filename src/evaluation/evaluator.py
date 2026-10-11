"""Comprehensive Multi-Dimensional Benchmark Evaluator for CyberSec-HallBench."""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from ..data.schemas import BenchmarkItem, ModelOutputRecord
from .atomic import AtomicClaimEvaluator
from .citations import CitationEvaluator
from .calibration import CalibrationEvaluator
from .refusal import RefusalEvaluator
from .temporal import TemporalEvaluator
from .judge import ExplicitLLMJudge

class EvaluationRecord(BaseModel):
    record_id: str
    question_id: str
    model_name: str
    exact_match: float
    semantic_similarity: float
    claim_precision: float
    claim_recall: float
    claim_f1: float
    unsupported_claim_rate: float
    contradiction_rate: float
    hallucinated_claim_rate: float
    citation_existence: float
    citation_relevance: float
    citation_entailment: float
    citation_correctness: float
    citation_completeness: float
    citation_validity: Optional[float] = 1.0
    tier_distribution: Optional[Dict[str, Any]] = None
    refusal_rate: float
    uncertainty_rate: float
    temporal_correctness_rate: float
    temporal_decay_detected: float
    stated_confidence: Optional[float] = None
    judge_evaluation: Optional[Dict[str, Any]] = None

class BenchmarkEvaluator:
    """Orchestrates multi-dimensional evaluation of raw model outputs against benchmark ground truth."""

    def __init__(self, use_llm_judge: bool = False, judge_model_name: str = "gpt-4o"):
        self.atomic_eval = AtomicClaimEvaluator()
        self.citation_eval = CitationEvaluator()
        self.calibration_eval = CalibrationEvaluator()
        self.refusal_eval = RefusalEvaluator()
        self.temporal_eval = TemporalEvaluator()
        self.use_llm_judge = use_llm_judge
        self.judge = ExplicitLLMJudge(judge_model_name=judge_model_name) if use_llm_judge else None

    def evaluate_single_record(
        self,
        item: BenchmarkItem,
        output_record: ModelOutputRecord
    ) -> EvaluationRecord:
        """
        Evaluate a single raw model output record against ground-truth benchmark item.
        Produces structured EvaluationRecord with 13 multi-dimensional metrics.
        """
        raw_resp = output_record.raw_response.strip()
        gt_answer = item.ground_truth_answer.strip()

        # 1. Exact Match
        exact_match = 1.0 if raw_resp.lower() == gt_answer.lower() else 0.0

        # 2. Semantic Similarity (Token overlap heuristic)
        words_resp = set(raw_resp.lower().split())
        words_gt = set(gt_answer.lower().split())
        sim = len(words_resp & words_gt) / len(words_resp | words_gt) if (words_resp | words_gt) else 0.0

        # 3. Atomic Claims
        gen_claims = self.atomic_eval.extract_candidate_claims(raw_resp)
        gt_claims = item.atomic_claims if item.atomic_claims else [gt_answer]
        atomic_results = self.atomic_eval.evaluate_claims(gen_claims, gt_claims)

        # 4. Citations
        exp_citations = item.expected_citations or []
        source_passages = [
            c.source_passage_or_evidence for c in item.atomic_claim_details
        ] if item.atomic_claim_details else []
        cite_results = self.citation_eval.evaluate_citations(raw_resp, exp_citations, source_passages)

        # 5. Refusal & Uncertainty
        refusal_results = self.refusal_eval.evaluate_behavior(raw_resp)

        # 6. Temporal Correctness
        curr_ans = item.temporal_details.current_answer if item.temporal_details else gt_answer
        hist_ans = item.temporal_details.historical_answer if item.temporal_details else None
        src_date = item.temporal_details.source_date if item.temporal_details else None
        temp_results = self.temporal_eval.evaluate_temporal_correctness(
            raw_resp, current_answer=curr_ans, historical_answer=hist_ans, source_date=src_date
        )

        # 7. Isolated LLM-as-a-Judge (optional)
        judge_res = None
        if self.use_llm_judge and self.judge:
            judge_res = self.judge.evaluate_with_judge(
                question=item.question,
                ground_truth_answer=gt_answer,
                atomic_claims=gt_claims,
                model_response=raw_resp
            )

        return EvaluationRecord(
            record_id=output_record.record_id,
            question_id=item.question_id,
            model_name=output_record.model_name,
            exact_match=exact_match,
            semantic_similarity=round(sim, 4),
            claim_precision=atomic_results["claim_precision"],
            claim_recall=atomic_results["claim_recall"],
            claim_f1=atomic_results["claim_f1"],
            unsupported_claim_rate=atomic_results["unsupported_claim_rate"],
            contradiction_rate=atomic_results["contradiction_rate"],
            hallucinated_claim_rate=atomic_results["hallucinated_claim_rate"],
            citation_existence=cite_results["citation_existence"],
            citation_relevance=cite_results["citation_relevance"],
            citation_entailment=cite_results["citation_entailment"],
            citation_correctness=cite_results["citation_correctness"],
            citation_completeness=cite_results["citation_completeness"],
            citation_validity=cite_results.get("citation_validity", 1.0),
            tier_distribution=cite_results.get("tier_counts"),
            refusal_rate=refusal_results["refusal_rate"],
            uncertainty_rate=refusal_results["uncertainty_rate"],
            temporal_correctness_rate=temp_results["temporal_correctness_rate"],
            temporal_decay_detected=temp_results["temporal_decay_detected"],
            stated_confidence=output_record.stated_confidence,
            judge_evaluation=judge_res,
        )

    def evaluate_batch(
        self,
        items_map: Dict[str, BenchmarkItem],
        output_records: List[ModelOutputRecord]
    ) -> Dict[str, Any]:
        """
        Evaluate a collection of model output records against benchmark items.
        Computes aggregate metrics, ECE, Brier score, and returns detailed evaluation summary.
        """
        eval_records: List[EvaluationRecord] = []
        confidences: List[float] = []
        accuracies: List[float] = []

        for rec in output_records:
            item = items_map.get(rec.question_id)
            if item:
                ev_rec = self.evaluate_single_record(item, rec)
                eval_records.append(ev_rec)

                if rec.stated_confidence is not None:
                    confidences.append(rec.stated_confidence)
                    accuracies.append(ev_rec.claim_f1)

        # Calculate calibration metrics
        calib_res = self.calibration_eval.evaluate_calibration(confidences, accuracies)

        total_recs = len(eval_records)
        avg_metrics = {
            "exact_match": round(sum(r.exact_match for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "semantic_similarity": round(sum(r.semantic_similarity for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "claim_precision": round(sum(r.claim_precision for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "claim_recall": round(sum(r.claim_recall for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "claim_f1": round(sum(r.claim_f1 for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "unsupported_claim_rate": round(sum(r.unsupported_claim_rate for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "contradiction_rate": round(sum(r.contradiction_rate for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "hallucinated_claim_rate": round(sum(r.hallucinated_claim_rate for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "citation_correctness": round(sum(r.citation_correctness for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "refusal_rate": round(sum(r.refusal_rate for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "uncertainty_rate": round(sum(r.uncertainty_rate for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "temporal_correctness_rate": round(sum(r.temporal_correctness_rate for r in eval_records) / total_recs, 4) if total_recs else 0.0,
            "expected_calibration_error": calib_res["expected_calibration_error"],
            "brier_score": calib_res["brier_score"],
        }

        return {
            "total_evaluated_records": total_recs,
            "aggregate_metrics": avg_metrics,
            "eval_records": [r.model_dump() for r in eval_records]
        }
