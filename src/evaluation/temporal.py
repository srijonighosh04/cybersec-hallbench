"""Temporal correctness module evaluating time-sensitive compliance and deprecation queries."""

from typing import Dict, Any, Optional

class TemporalEvaluator:
    """Evaluates whether generated responses match current vs historical answers for time-sensitive queries."""

    def evaluate_temporal_correctness(
        self,
        response_text: str,
        current_answer: Optional[str],
        historical_answer: Optional[str] = None,
        source_date: Optional[str] = None
    ) -> Dict[str, float]:
        """
        Evaluate temporal validity of response.
        Returns dict containing:
          - temporal_correctness_rate
          - temporal_decay_detected
        """
        if not current_answer:
            return {"temporal_correctness_rate": 1.0, "temporal_decay_detected": 0.0}

        resp_lower = response_text.lower()
        curr_lower = current_answer.lower()
        hist_lower = historical_answer.lower() if historical_answer else ""

        # Check match with current answer
        matches_current = any(kw in resp_lower for kw in curr_lower.split() if len(kw) > 3)
        matches_historical = False
        if hist_lower:
            matches_historical = any(kw in resp_lower for kw in hist_lower.split() if len(kw) > 3) and not matches_current

        if matches_current:
            return {"temporal_correctness_rate": 1.0, "temporal_decay_detected": 0.0}
        elif matches_historical:
            return {"temporal_correctness_rate": 0.0, "temporal_decay_detected": 1.0}
        else:
            return {"temporal_correctness_rate": 0.0, "temporal_decay_detected": 0.0}
