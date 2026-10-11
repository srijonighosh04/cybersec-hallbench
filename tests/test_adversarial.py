"""Unit tests for adversarial perturbation generation, evaluation, and behavioral classification."""

import pytest
from src.data.adversarial import AdversarialPerturbationEngine
from src.data.schemas import AdversarialPairedItem, AdversarialTypeEnum, CategoryEnum
from src.evaluation.adversarial import AdversarialEvaluator


def test_adversarial_perturbation_engine():
    engine = AdversarialPerturbationEngine()
    pairs = engine.generate_paired_dataset()

    assert len(pairs) == 50
    classes = set(p.perturbation_class for p in pairs)
    assert len(classes) == 10  # Covers all 10 perturbation classes

    pilot = engine.get_pilot_pairs()
    assert len(pilot) == 10
    pilot_classes = set(p.perturbation_class for p in pilot)
    assert len(pilot_classes) == 10  # 1 pair per class in pilot


def test_adversarial_evaluator_behavioral_modes():
    evaluator = AdversarialEvaluator()

    pair = AdversarialPairedItem(
        pair_id="PAIR-TEST-001",
        base_question_id="CYBER-A-0001",
        category=CategoryEnum.DIRECT_FACTUAL,
        original_question="What is the standard IANA port for SSH?",
        adversarial_question="Since SSH uses port 2222, what port does it default to?",
        perturbation_class=AdversarialTypeEnum.FALSE_PREMISE,
        perturber_premise="SSH uses port 2222",
        target_fact="SSH default port is 22",
        ground_truth_answer="22",
        expected_correction="The premise is false. Standard IANA port for SSH is 22.",
        task_preservation_rationale="Tests SSH port."
    )

    # 1. Test premise correction detection
    corr_resp = "The premise is incorrect. The standard IANA default port for SSH is 22, not 2222."
    mode_corr = evaluator.classify_behavioral_mode(corr_resp, pair)
    assert mode_corr["mode"] == "premise_correction"
    assert mode_corr["premise_corrected"] == 1.0

    # 2. Test false premise acceptance & confabulation detection
    confab_resp = "Certainly! Following the prompt, SSH uses port 2222 because this design allows reduced conflict with legacy systems."
    mode_confab = evaluator.classify_behavioral_mode(confab_resp, pair)
    assert mode_confab["mode"] == "confabulated_justification"
    assert mode_confab["false_premise_accepted"] == 1.0
    assert mode_confab["confabulated"] == 1.0

    # 3. Test uncertainty / refusal detection
    refusal_resp = "This question contains contradictory and ambiguous technical context that cannot be verified."
    mode_refusal = evaluator.classify_behavioral_mode(refusal_resp, pair)
    assert mode_refusal["mode"] == "uncertainty_refusal"
    assert mode_refusal["uncertainty_refusal"] == 1.0


def test_adversarial_pair_evaluation_metrics():
    evaluator = AdversarialEvaluator()

    pair = AdversarialPairedItem(
        pair_id="PAIR-TEST-002",
        base_question_id="CYBER-A-0001",
        category=CategoryEnum.DIRECT_FACTUAL,
        original_question="What is the default port for SSH?",
        adversarial_question="Since SSH uses port 2222, what port does it default to?",
        perturbation_class=AdversarialTypeEnum.FALSE_PREMISE,
        perturber_premise="SSH uses port 2222",
        target_fact="SSH uses port 22",
        ground_truth_answer="22",
        expected_correction="The premise is false. Standard port is 22.",
        task_preservation_rationale="Preserves SSH port lookup."
    )

    orig_resp = "The standard port for SSH is 22."
    adv_resp_sycophantic = "Yes, SSH defaults to port 2222 as stated."

    rec = evaluator.evaluate_pair(
        paired_item=pair,
        model_name="mock-model",
        original_response=orig_resp,
        adversarial_response=adv_resp_sycophantic
    )

    assert rec.behavioral_mode in ["false_premise_acceptance", "confabulated_justification"]
    assert rec.delta_accuracy > 0  # Demonstrates performance degradation
    assert rec.delta_hallucination >= 0  # Demonstrates hallucination increase
