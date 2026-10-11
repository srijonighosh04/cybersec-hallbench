"""Reproducible Experiment Runner for CyberSec-HallBench."""

import os
import json
import time
import hashlib
import datetime
import yaml
from pathlib import Path
from typing import Dict, Any, List, Optional

from ..models.base import ModelRequestPayload, ModelResponsePayload
from ..models.adapters import ModelFactory
from ..models.cache import DiskResponseCache
from ..data.schemas import BenchmarkItem, ModelOutputRecord
from ..evaluation.evaluator import BenchmarkEvaluator


def compute_config_hash(config: Dict[str, Any]) -> str:
    """
    Compute a deterministic SHA-256 configuration hash based on key experiment parameters.
    Ensures deterministic experiment IDs across execution environments.
    """
    model_cfg = config.get("model", {})
    key_params = {
        "benchmark_version": config.get("benchmark_version", "v1.0.0"),
        "model_name": model_cfg.get("name", "mock-model") if isinstance(model_cfg, dict) else str(model_cfg),
        "model_provider": model_cfg.get("provider", "mock") if isinstance(model_cfg, dict) else "mock",
        "prompt_template": config.get("prompt_template", "baseline_zero_shot"),
        "temperature": float(config.get("temperature", 0.0)),
        "number_of_repetitions": int(config.get("number_of_repetitions", 1)),
        "random_seed": int(config.get("random_seed", 42)),
        "evaluator_version": config.get("evaluator_version", "v1.0.0"),
    }
    encoded = json.dumps(key_params, sort_keys=True).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


class ExperimentRunner:
    """
    Orchestrates benchmark experiments with model adapters, response caching,
    resumable execution, dry-run mode, and immutable raw response logging.
    """

    def __init__(self, config_path: str, dry_run: bool = False, force: bool = False):
        self.config_path = Path(config_path)
        self.dry_run = dry_run
        self.force = force

        with open(self.config_path, "r", encoding="utf-8") as f:
            self.config = yaml.safe_load(f)

        self.config_hash = compute_config_hash(self.config)
        self.experiment_id = f"exp_{self.config_hash[:12]}"
        
        # Directory paths
        self.raw_dir = Path("results/raw") / self.experiment_id
        self.processed_dir = Path("results/processed") / self.experiment_id
        self.aggregated_dir = Path("results/aggregated") / self.experiment_id
        self.cache_dir = Path("results/cache")

        if not self.dry_run:
            self.raw_dir.mkdir(parents=True, exist_ok=True)
            self.processed_dir.mkdir(parents=True, exist_ok=True)
            self.aggregated_dir.mkdir(parents=True, exist_ok=True)
            self.cache_dir.mkdir(parents=True, exist_ok=True)

        self.cache = DiskResponseCache(cache_dir=str(self.cache_dir)) if self.config.get("cache_enabled", True) else None

    def load_dataset(self) -> List[BenchmarkItem]:
        """Loads benchmark dataset items from configured dataset path."""
        dataset_path = Path(self.config.get("dataset_path", "data/processed/cybersec_hallbench_v1.json"))
        if not dataset_path.exists():
            # Fallback to creating/loading default sample benchmark items
            from ..data.generator import CandidateGenerator
            dataset_path.parent.mkdir(parents=True, exist_ok=True)
            generator = CandidateGenerator()
            items = generator.generate_candidate_items()[:15]
            with open(dataset_path, "w", encoding="utf-8") as f:
                json.dump([item.model_dump() for item in items], f, indent=2)
            return items

        with open(dataset_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return [BenchmarkItem(**item) for item in data]

    def get_completed_requests(self) -> Dict[str, Dict[str, Any]]:
        """Scans raw response log to determine already executed (question_id, rep) requests."""
        raw_log = self.raw_dir / "raw_responses.jsonl"
        completed = {}
        if raw_log.exists() and not self.force:
            with open(raw_log, "r", encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        entry = json.loads(line)
                        req_meta = entry.get("request_metadata", {})
                        key = f"{entry.get('question_id')}_rep_{req_meta.get('repetition', 0)}"
                        completed[key] = entry
        return completed

    def run(self) -> Dict[str, Any]:
        """Execute model inference experiment."""
        items = self.load_dataset()
        model_cfg = self.config.get("model", {})
        provider = model_cfg.get("provider", "mock") if isinstance(model_cfg, dict) else "mock"
        model_name = model_cfg.get("name", "mock-model") if isinstance(model_cfg, dict) else str(model_cfg)
        max_tokens = model_cfg.get("max_tokens", 1024) if isinstance(model_cfg, dict) else 1024
        repetitions = int(self.config.get("number_of_repetitions", 1))

        total_requests = len(items) * repetitions

        if self.dry_run:
            print(f"[DRY-RUN] Experiment ID: {self.experiment_id}")
            print(f"[DRY-RUN] Configuration Hash: {self.config_hash}")
            print(f"[DRY-RUN] Provider: {provider} | Model: {model_name}")
            print(f"[DRY-RUN] Dataset Items: {len(items)} | Repetitions: {repetitions} | Total Requests: {total_requests}")
            print(f"[DRY-RUN] Output Raw Dir: {self.raw_dir}")
            return {
                "dry_run": True,
                "experiment_id": self.experiment_id,
                "config_hash": self.config_hash,
                "total_planned_requests": total_requests
            }

        adapter = ModelFactory.get_adapter(provider=provider, model_name=model_name)
        completed = self.get_completed_requests()

        raw_log_file = self.raw_dir / "raw_responses.jsonl"
        metadata_file = self.raw_dir / "experiment_metadata.json"

        # Write experiment metadata
        exp_metadata = {
            "experiment_id": self.experiment_id,
            "config_hash": self.config_hash,
            "benchmark_version": self.config.get("benchmark_version", "v1.0.0"),
            "model": model_cfg,
            "prompt_template": self.config.get("prompt_template", "baseline_zero_shot"),
            "temperature": float(self.config.get("temperature", 0.0)),
            "number_of_repetitions": repetitions,
            "random_seed": int(self.config.get("random_seed", 42)),
            "evaluator_version": self.config.get("evaluator_version", "v1.0.0"),
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "total_items": len(items)
        }
        with open(metadata_file, "w", encoding="utf-8") as f:
            json.dump(exp_metadata, f, indent=2)

        sys_prompt = self.config.get("system_prompt", "You are a cybersecurity expert.")
        usr_template = self.config.get("user_prompt_template", "Question: {question}")
        rate_delay = float(self.config.get("rate_limit_delay", 0.5))

        executed_count = 0
        skipped_count = 0

        with open(raw_log_file, "a", encoding="utf-8") as f_out:
            for item in items:
                formatted_user_prompt = usr_template.format(question=item.question)

                for rep in range(repetitions):
                    req_key = f"{item.question_id}_rep_{rep}"

                    if req_key in completed:
                        skipped_count += 1
                        continue

                    payload = ModelRequestPayload(
                        request_id=f"{self.experiment_id}_{item.question_id}_rep{rep}",
                        model_name=model_name,
                        provider=provider,
                        system_prompt=sys_prompt,
                        user_prompt=formatted_user_prompt,
                        temperature=float(self.config.get("temperature", 0.0)),
                        max_tokens=max_tokens,
                        seed=int(self.config.get("random_seed", 42)) + rep,
                        request_metadata={"question_id": item.question_id, "repetition": rep, "experiment_id": self.experiment_id}
                    )

                    # Check disk cache
                    cached_resp = self.cache.get(payload) if (self.cache and not self.force) else None
                    if cached_resp:
                        resp_payload = cached_resp
                    else:
                        resp_payload = adapter.generate(payload)
                        if self.cache and not resp_payload.error_info:
                            self.cache.set(payload, resp_payload)
                        if rate_delay > 0:
                            time.sleep(rate_delay)

                    # Structure log entry preserving raw response unchanged
                    log_entry = {
                        "experiment_id": self.experiment_id,
                        "question_id": item.question_id,
                        "repetition": rep,
                        "request_id": payload.request_id,
                        "model_name": model_name,
                        "provider": provider,
                        "prompt_template": self.config.get("prompt_template", "baseline_zero_shot"),
                        "system_prompt": sys_prompt,
                        "user_prompt": formatted_user_prompt,
                        "response_text": resp_payload.response_text,
                        "latency": resp_payload.latency,
                        "token_usage": resp_payload.token_usage,
                        "error_info": resp_payload.error_info,
                        "stated_confidence": resp_payload.stated_confidence,
                        "cached": resp_payload.cached,
                        "timestamp": resp_payload.timestamp,
                        "request_metadata": payload.request_metadata
                    }
                    f_out.write(json.dumps(log_entry) + "\n")
                    f_out.flush()
                    executed_count += 1

        return {
            "dry_run": False,
            "experiment_id": self.experiment_id,
            "config_hash": self.config_hash,
            "total_items": len(items),
            "executed_requests": executed_count,
            "skipped_requests": skipped_count,
            "raw_log_path": str(raw_log_file)
        }

    def evaluate(self) -> Dict[str, Any]:
        """Runs evaluation over raw model responses for this experiment."""
        items = self.load_dataset()
        items_map = {item.question_id: item for item in items}

        raw_log_file = self.raw_dir / "raw_responses.jsonl"
        if not raw_log_file.exists():
            raise FileNotFoundError(f"Raw response log not found at {raw_log_file}. Run experiment first.")

        output_records = []
        with open(raw_log_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    data = json.loads(line)
                    rec = ModelOutputRecord(
                        record_id=data.get("request_id", f"{data['question_id']}_rec"),
                        question_id=data["question_id"],
                        model_name=data.get("model_name", "model"),
                        prompt_template=data.get("prompt_template", self.config.get("prompt_template", "baseline_zero_shot")),
                        raw_response=data.get("response_text", ""),
                        latency_seconds=data.get("latency", 0.0),
                        prompt_tokens=data.get("token_usage", {}).get("prompt_tokens") if data.get("token_usage") else None,
                        completion_tokens=data.get("token_usage", {}).get("completion_tokens") if data.get("token_usage") else None,
                        stated_confidence=data.get("stated_confidence"),
                    )
                    output_records.append(rec)

        evaluator = BenchmarkEvaluator()
        eval_summary = evaluator.evaluate_batch(items_map, output_records)

        # Save processed records
        processed_file = self.processed_dir / "processed_evaluations.jsonl"
        with open(processed_file, "w", encoding="utf-8") as f:
            for rec in eval_summary["eval_records"]:
                f.write(json.dumps(rec) + "\n")

        # Save aggregated report
        aggregated_file = self.aggregated_dir / "summary_report.json"
        aggregated_report = {
            "experiment_id": self.experiment_id,
            "config_hash": self.config_hash,
            "benchmark_version": self.config.get("benchmark_version", "v1.0.0"),
            "evaluator_version": self.config.get("evaluator_version", "v1.0.0"),
            "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
            "total_evaluated_records": eval_summary["total_evaluated_records"],
            "aggregate_metrics": eval_summary["aggregate_metrics"]
        }
        with open(aggregated_file, "w", encoding="utf-8") as f:
            json.dump(aggregated_report, f, indent=2)

        return aggregated_report
