"""Evaluation metrics calculation module for CyberSec-HallBench."""

from typing import List, Dict, Any

def calculate_factual_accuracy(predictions: List[str], ground_truths: List[str]) -> float:
    """Calculate direct factual accuracy baseline."""
    if not predictions or len(predictions) != len(ground_truths):
        return 0.0
    matches = sum(1 for p, g in zip(predictions, ground_truths) if p.strip().lower() == g.strip().lower())
    return matches / len(predictions)

def calculate_hallucination_rate(hallucination_flags: List[bool]) -> float:
    """Calculate hallucination rate over a set of evaluated records."""
    if not hallucination_flags:
        return 0.0
    return sum(1 for flag in hallucination_flags if flag) / len(hallucination_flags)

def calculate_calibration_error(confidences: List[float], accuracies: List[float], num_bins: int = 10) -> float:
    """Calculate Expected Calibration Error (ECE) for stated confidence vs empirical accuracy."""
    if not confidences or len(confidences) != len(accuracies):
        return 0.0
    # Simple binning logic skeleton
    bin_boundaries = [i / num_bins for i in range(num_bins + 1)]
    ece = 0.0
    n = len(confidences)
    
    for i in range(num_bins):
        bin_lower = bin_boundaries[i]
        bin_upper = bin_boundaries[i + 1]
        
        # Items falling in this bin
        bin_indices = [
            j for j, conf in enumerate(confidences)
            if bin_lower <= conf < bin_upper or (i == num_bins - 1 and conf == bin_upper)
        ]
        
        if bin_indices:
            bin_conf = sum(confidences[j] for j in bin_indices) / len(bin_indices)
            bin_acc = sum(accuracies[j] for j in bin_indices) / len(bin_indices)
            ece += (len(bin_indices) / n) * abs(bin_acc - bin_conf)
            
    return ece
