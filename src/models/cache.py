"""Disk response cache and retry handling for model requests."""

import json
import time
import random
from pathlib import Path
from typing import Dict, Any, Optional, Callable
from .base import ModelRequestPayload, ModelResponsePayload

class DiskResponseCache:
    """Manages disk-backed response caching to avoid re-querying identical requests."""

    def __init__(self, cache_dir: Path | str = None):
        root = Path(cache_dir) if cache_dir else Path(__file__).resolve().parent.parent.parent / "results" / "cache"
        self.cache_file = root / "model_cache.jsonl"
        self.cache_file.parent.mkdir(parents=True, exist_ok=True)
        self._cache: Dict[str, Dict[str, Any]] = {}
        self.load_cache()

    def load_cache(self) -> None:
        """Load cached response records from disk."""
        if not self.cache_file.is_file():
            return
        with open(self.cache_file, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    try:
                        data = json.loads(line)
                        req_id = data.get("request_id")
                        if req_id:
                            self._cache[req_id] = data
                    except Exception:
                        pass

    def get(self, key: str | ModelRequestPayload) -> Optional[ModelResponsePayload]:
        """Retrieve cached response by request_id or ModelRequestPayload."""
        req_id = key.request_id if isinstance(key, ModelRequestPayload) else str(key)
        if req_id in self._cache:
            data = dict(self._cache[req_id])
            data["cached"] = True
            return ModelResponsePayload(**data)
        return None

    def put(self, response: ModelResponsePayload) -> None:
        """Store response payload in cache disk file."""
        if response.request_id in self._cache:
            return
        data = response.model_dump()
        self._cache[response.request_id] = data
        with open(self.cache_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(data) + "\n")

    def set(self, request: ModelRequestPayload, response: ModelResponsePayload) -> None:
        """Alias for put method storing response by payload."""
        self.put(response)

    def clear(self) -> None:
        """Clear memory and disk cache."""
        self._cache.clear()
        if self.cache_file.is_file():
            self.cache_file.unlink()

def retry_with_exponential_backoff(
    func: Callable[[], ModelResponsePayload],
    max_retries: int = 3,
    initial_delay: float = 1.0,
    backoff_factor: float = 2.0
) -> ModelResponsePayload:
    """Execute function with exponential backoff retries for transient errors."""
    delay = initial_delay
    last_response = None
    
    for attempt in range(1, max_retries + 1):
        try:
            response = func()
            if response.error_info is None:
                return response
            last_response = response
        except Exception as e:
            last_response = ModelResponsePayload(
                request_id="ERROR",
                model_name="unknown",
                provider="unknown",
                user_prompt="",
                error_info=str(e)
            )

        if attempt < max_retries:
            sleep_time = delay + random.uniform(0, 0.5)
            time.sleep(sleep_time)
            delay *= backoff_factor

    return last_response if last_response else ModelResponsePayload(
        request_id="ERROR", model_name="unknown", provider="unknown", user_prompt="", error_info="Max retries exceeded"
    )
