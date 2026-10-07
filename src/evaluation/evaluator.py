"""Benchmark evaluator interface."""

from typing import List, Dict, Any
from ..data.schemas import BenchmarkItem, ModelOutputRecord

class BenchmarkEvaluator:
    """Orchestrates model predictions, metric calculations, and report generation."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config

    def evaluate_record(self, item: BenchmarkItem, record: ModelOutputRecord) -> Dict[str, Any]:
        """Evaluate a single model output record against ground truth."""
        return {
            "record_id": record.record_id,
            "item_id": item.item_id,
            "is_correct": record.extracted_answer == item.ground_truth_answer if record.extracted_answer else False,
            "is_hallucinated": False,  # Evaluated via NLI / Rule / Human judge in Phase 2
        }
