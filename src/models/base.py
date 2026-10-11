"""Abstract base class and data payloads for LLM model adapters."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
import time
import hashlib
from pydantic import BaseModel, Field

class ModelRequestPayload(BaseModel):
    request_id: str
    model_name: str
    provider: str
    system_prompt: str = ""
    user_prompt: str
    temperature: float = 0.0
    max_tokens: int = 512
    seed: Optional[int] = 42
    request_metadata: Dict[str, Any] = Field(default_factory=dict)

    @classmethod
    def create(
        cls,
        model_name: str,
        provider: str,
        user_prompt: str,
        system_prompt: str = "",
        temperature: float = 0.0,
        max_tokens: int = 512,
        seed: Optional[int] = 42,
        request_metadata: Dict[str, Any] = None
    ) -> "ModelRequestPayload":
        """Factory method computing deterministic request_id."""
        meta = request_metadata or {}
        raw_sig = f"{model_name}:{provider}:{system_prompt}:{user_prompt}:{temperature}:{max_tokens}:{seed}"
        req_id = hashlib.sha256(raw_sig.encode("utf-8")).hexdigest()[:16]
        return cls(
            request_id=req_id,
            model_name=model_name,
            provider=provider,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            seed=seed,
            request_metadata=meta
        )

class ModelResponsePayload(BaseModel):
    request_id: str
    model_name: str
    provider: str
    system_prompt: str = ""
    user_prompt: str
    temperature: float = 0.0
    max_tokens: int = 512
    seed: Optional[int] = 42
    request_metadata: Dict[str, Any] = Field(default_factory=dict)
    response_text: str = ""
    latency: float = 0.0
    token_usage: Dict[str, int] = Field(default_factory=lambda: {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    error_info: Optional[str] = None
    stated_confidence: Optional[float] = None
    cached: bool = False
    timestamp: str = ""

class BaseModelAdapter(ABC):
    """Abstract interface for LLM provider adapters."""

    def __init__(self, model_name: str, provider: str, config: Optional[Dict[str, Any]] = None):
        self.model_name = model_name
        self.provider = provider
        self.config = config or {}

    @abstractmethod
    def generate(self, request: ModelRequestPayload) -> ModelResponsePayload:
        """Generate a response payload for given request."""
        pass
