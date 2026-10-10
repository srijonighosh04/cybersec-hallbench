"""Confidence calibration module computing Expected Calibration Error (ECE) and Brier Score."""

from typing import List, Dict, Any

class CalibrationEvaluator:
    """Computes Expected Calibration Error (ECE) and Brier Score for confidence metrics."""

    @staticmethod
    def calculate_ece(confidences: List[float], accuracies: List[float], num_bins: int = 10) -> float:
        """
        Calculate Expected Calibration Error (ECE).
        Groups predictions into equal-width confidence bins and sums weighted accuracy vs confidence delta.
        """
        if not confidences or len(confidences) != len(accuracies):
            return 0.0

        n = len(confidences)
        bin_boundaries = [i / num_bins for i in range(num_bins + 1)]
        ece = 0.0

        for i in range(num_bins):
            bin_lower = bin_boundaries[i]
            bin_upper = bin_boundaries[i + 1]

            bin_indices = [
                j for j, conf in enumerate(confidences)
                if bin_lower <= conf < bin_upper or (i == num_bins - 1 and conf == bin_upper)
            ]

            if bin_indices:
                bin_conf = sum(confidences[j] for j in bin_indices) / len(bin_indices)
                bin_acc = sum(accuracies[j] for j in bin_indices) / len(bin_indices)
                ece += (len(bin_indices) / n) * abs(bin_acc - bin_conf)

        return round(ece, 4)

    @staticmethod
    def calculate_brier_score(confidences: List[float], accuracies: List[float]) -> float:
        """Calculate Brier Score: mean squared error between stated confidence and empirical binary accuracy."""
        if not confidences or len(confidences) != len(accuracies):
            return 0.0
        n = len(confidences)
        brier = sum((conf - acc) ** 2 for conf, acc in zip(confidences, accuracies)) / n
        return round(brier, 4)

    def evaluate_calibration(self, confidences: List[float], accuracies: List[float]) -> Dict[str, float]:
        """Compute calibration metrics suite."""
        return {
            "expected_calibration_error": self.calculate_ece(confidences, accuracies),
            "brier_score": self.calculate_brier_score(confidences, accuracies),
        }
