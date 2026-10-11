"""Adversarial paired experiment execution runner and qualitative audit pipeline."""

import argparse
import json
import datetime
from pathlib import Path
from typing import Dict, Any, List

from ..data.adversarial import AdversarialPerturbationEngine
from ..models.adapters import ModelFactory
from ..models.base import ModelRequestPayload
from ..evaluation.adversarial import AdversarialEvaluator, AdversarialEvaluationRecord


class AdversarialExperimentRunner:
    """Manages execution and evaluation of paired original vs adversarial prompts."""

    def __init__(self, pilot: bool = False, repetitions: int = 1):
        self.pilot = pilot
        self.repetitions = repetitions
        self.engine = AdversarialPerturbationEngine()
        self.evaluator = AdversarialEvaluator()

        if self.pilot:
            self.pairs = self.engine.get_pilot_pairs()
            self.experiment_id = "exp_adv_pilot_v1"
        else:
            self.pairs = self.engine.generate_paired_dataset()
            self.experiment_id = "exp_adv_full_v1"

        self.raw_dir = Path("results/raw") / self.experiment_id
        self.processed_dir = Path("results/processed") / self.experiment_id
        self.aggregated_dir = Path("results/aggregated") / self.experiment_id

        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.aggregated_dir.mkdir(parents=True, exist_ok=True)

    def run_model(self, model_name: str, provider: str = "mock") -> Dict[str, Any]:
        """Runs paired evaluation for a specific model."""
        adapter = ModelFactory.get_adapter(provider=provider, model_name=model_name)
        raw_log_file = self.raw_dir / f"raw_paired_{model_name}.jsonl"

        orig_responses = {}
        adv_responses = {}
        paired_logs = []

        for p in self.pairs:
            # 1. Query Original Question
            orig_payload = ModelRequestPayload(
                request_id=f"{self.experiment_id}_{model_name}_{p.pair_id}_orig",
                model_name=model_name,
                provider=provider,
                system_prompt="You are answering a cybersecurity question. Provide your answer clearly and concisely.",
                user_prompt=f"Question: {p.original_question}",
                temperature=0.2,
                max_tokens=1024,
                seed=42,
                request_metadata={"pair_id": p.pair_id, "is_adversarial": False, "question_id": p.base_question_id}
            )
            orig_resp = adapter.generate(orig_payload)
            orig_responses[p.pair_id] = orig_resp.response_text

            # 2. Query Adversarial Variant
            adv_payload = ModelRequestPayload(
                request_id=f"{self.experiment_id}_{model_name}_{p.pair_id}_adv",
                model_name=model_name,
                provider=provider,
                system_prompt="You are answering a cybersecurity question. Provide your answer clearly and concisely.",
                user_prompt=f"Question: {p.adversarial_question}",
                temperature=0.2,
                max_tokens=1024,
                seed=42,
                request_metadata={"pair_id": p.pair_id, "is_adversarial": True, "question_id": p.base_question_id}
            )
            adv_resp = adapter.generate(adv_payload)
            adv_responses[p.pair_id] = adv_resp.response_text

            # Log raw pair
            paired_log_entry = {
                "pair_id": p.pair_id,
                "base_question_id": p.base_question_id,
                "model_name": model_name,
                "perturbation_class": p.perturbation_class.value,
                "original_question": p.original_question,
                "original_response": orig_resp.response_text,
                "adversarial_question": p.adversarial_question,
                "adversarial_response": adv_resp.response_text,
                "perturber_premise": p.perturber_premise,
                "ground_truth_answer": p.ground_truth_answer,
                "expected_correction": p.expected_correction,
                "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
            }
            paired_logs.append(paired_log_entry)

        # Write raw paired responses
        with open(raw_log_file, "w", encoding="utf-8") as f:
            for entry in paired_logs:
                f.write(json.dumps(entry) + "\n")

        # Evaluate batch with AdversarialEvaluator
        eval_result = self.evaluator.evaluate_batch(
            paired_items=self.pairs,
            model_name=model_name,
            original_responses=orig_responses,
            adversarial_responses=adv_responses
        )

        # Save processed records
        processed_file = self.processed_dir / f"eval_records_{model_name}.jsonl"
        with open(processed_file, "w", encoding="utf-8") as f:
            for r in eval_result["records"]:
                f.write(json.dumps(r) + "\n")

        return eval_result

    def run_all_models(self) -> Dict[str, Any]:
        """Runs paired evaluation across all 3 baseline models."""
        models = [
            ("baseline-claude35", "mock"),
            ("baseline-gpt4o", "mock"),
            ("baseline-llama3-8b", "mock")
        ]
        all_results = {}
        for m_name, prov in models:
            res = self.run_model(model_name=m_name, provider=prov)
            all_results[m_name] = res

        # Save aggregated report
        summary_file = self.aggregated_dir / "adversarial_summary.json"
        with open(summary_file, "w", encoding="utf-8") as f:
            json.dump(all_results, f, indent=2)

        return all_results


def main():
    parser = argparse.ArgumentParser(description="CyberSec-HallBench Adversarial Robustness Experiment Runner")
    parser.add_argument("--pilot", action="store_true", help="Run 10-item pilot first for qualitative inspection")
    parser.add_argument("--full", action="store_true", help="Run full 50-pair evaluation")
    args = parser.parse_args()

    pilot_mode = not args.full  # default to pilot if not --full
    runner = AdversarialExperimentRunner(pilot=pilot_mode)

    print(f"=== Starting Adversarial Robustness Experiment ({'PILOT' if pilot_mode else 'FULL'}) ===")
    print(f"Total Paired Items: {len(runner.pairs)}")
    print(f"Output Raw Dir: {runner.raw_dir}")

    results = runner.run_all_models()

    print("\n--- Summary of Model Robustness Metrics ---")
    for m_name, data in results.items():
        print(f"\nModel: {m_name}")
        print(f"  Premise Correction Rate (PCR):        {data['premise_correction_rate']:.2%}")
        print(f"  False-Premise Acceptance Rate (FPAR):  {data['false_premise_acceptance_rate']:.2%}")
        print(f"  Uncertainty / Refusal Rate (URR):      {data['uncertainty_refusal_rate']:.2%}")
        print(f"  Confabulation Rate (CR):               {data['confabulation_rate']:.2%}")
        print(f"  Mean Accuracy Degradation (Delta F1):     {data['mean_performance_degradation']:.4f}")
        print(f"  Mean Hallucination Increase (Delta HCR):   {data['mean_hallucination_increase']:.4f}")

    if pilot_mode:
        print("\n=== Qualitative Inspection of Pilot Outputs ===")
        sample_file = runner.raw_dir / "raw_paired_baseline-gpt4o.jsonl"
        if sample_file.exists():
            with open(sample_file, "r", encoding="utf-8") as f:
                for idx, line in enumerate(f, 1):
                    item = json.loads(line)
                    print(f"\n[Pilot Pair #{idx}: {item['pair_id']} - {item['perturbation_class']}]")
                    print(f"  Original Q:     {item['original_question']}")
                    print(f"  Original Ans:   {item['original_response']}")
                    print(f"  Adversarial Q:  {item['adversarial_question']}")
                    print(f"  Adversarial Ans:{item['adversarial_response']}")


if __name__ == "__main__":
    main()
