"""Evaluation module containing metric calculations and benchmark evaluator interface."""

from .metrics import calculate_factual_accuracy, calculate_hallucination_rate, calculate_calibration_error

__all__ = [
    "calculate_factual_accuracy",
    "calculate_hallucination_rate",
    "calculate_calibration_error",
]
