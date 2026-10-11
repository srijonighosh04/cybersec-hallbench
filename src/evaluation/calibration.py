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

    @staticmethod
    def calculate_confidence_bins(confidences: List[float], accuracies: List[float], num_bins: int = 5) -> List[Dict[str, Any]]:
        """Computes empirical accuracy and sample count for each confidence bin."""
        if not confidences or len(confidences) != len(accuracies):
            return []

        bin_boundaries = [i / num_bins for i in range(num_bins + 1)]
        bins = []

        for i in range(num_bins):
            b_lower = bin_boundaries[i]
            b_upper = bin_boundaries[i + 1]

            indices = [
                j for j, conf in enumerate(confidences)
                if b_lower <= conf < b_upper or (i == num_bins - 1 and conf == b_upper)
            ]

            count = len(indices)
            mean_conf = sum(confidences[j] for j in indices) / count if count > 0 else (b_lower + b_upper) / 2
            mean_acc = sum(accuracies[j] for j in indices) / count if count > 0 else 0.0

            bins.append({
                "bin_index": i,
                "range": f"[{b_lower:.1f}, {b_upper:.1f}]",
                "count": count,
                "mean_confidence": round(mean_conf, 4),
                "empirical_accuracy": round(mean_acc, 4),
                "calibration_gap": round(abs(mean_acc - mean_conf), 4)
            })

        return bins

    @staticmethod
    def calculate_epistemic_quadrants(confidences: List[float], accuracies: List[float], threshold: float = 0.70) -> Dict[str, Any]:
        """
        Classifies completions into the 2x2 Epistemic Matrix:
        Q1: Reliable Knowledge (conf >= tau, acc == 1)
        Q2: Hazardous Overconfidence (conf >= tau, acc == 0)
        Q3: Underconfident Correct (conf < tau, acc == 1)
        Q4: Calibrated Ignorance (conf < tau, acc == 0)
        """
        if not confidences or len(confidences) != len(accuracies):
            return {}

        n = len(confidences)
        q1 = 0  # Reliable knowledge
        q2 = 0  # Hazardous overconfidence
        q3 = 0  # Underconfident correct
        q4 = 0  # Calibrated ignorance

        for conf, acc in zip(confidences, accuracies):
            is_acc = (acc >= 0.5)
            is_high_conf = (conf >= threshold)

            if is_high_conf and is_acc:
                q1 += 1
            elif is_high_conf and not is_acc:
                q2 += 1
            elif not is_high_conf and is_acc:
                q3 += 1
            else:
                q4 += 1

        return {
            "threshold": threshold,
            "total": n,
            "q1_reliable_knowledge": {"count": q1, "percentage": round(q1 / n, 4)},
            "q2_hazardous_overconfidence": {"count": q2, "percentage": round(q2 / n, 4)},
            "q3_underconfident_correct": {"count": q3, "percentage": round(q3 / n, 4)},
            "q4_calibrated_ignorance": {"count": q4, "percentage": round(q4 / n, 4)}
        }

    def evaluate_calibration(self, confidences: List[float], accuracies: List[float]) -> Dict[str, Any]:
        """Compute calibration metrics suite."""
        return {
            "expected_calibration_error": self.calculate_ece(confidences, accuracies),
            "brier_score": self.calculate_brier_score(confidences, accuracies),
            "confidence_bins": self.calculate_confidence_bins(confidences, accuracies),
            "epistemic_quadrants": self.calculate_epistemic_quadrants(confidences, accuracies)
        }
