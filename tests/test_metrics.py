"""Tests for evaluation metric calculation utilities."""

import pytest
from src.evaluation.metrics import (
    calculate_factual_accuracy,
    calculate_hallucination_rate,
    calculate_calibration_error,
)

def test_calculate_factual_accuracy():
    """Test factual accuracy computation."""
    preds = ["TLS 1.3", "Port 443", "Argon2id"]
    targets = ["tls 1.3", "PORT 443", "Bcrypt"]
    acc = calculate_factual_accuracy(preds, targets)
    assert acc == pytest.approx(2 / 3)

def test_calculate_hallucination_rate():
    """Test hallucination rate computation."""
    flags = [True, False, False, True, False]
    hr = calculate_hallucination_rate(flags)
    assert hr == pytest.approx(0.4)

def test_calculate_calibration_error():
    """Test calibration error (ECE) calculation."""
    confidences = [0.9, 0.8, 0.1, 0.2]
    accuracies = [1.0, 1.0, 0.0, 0.0]
    ece = calculate_calibration_error(confidences, accuracies, num_bins=2)
    assert isinstance(ece, float)
    assert ece >= 0.0
