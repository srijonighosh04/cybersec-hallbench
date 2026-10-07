"""Abstract base class for LLM evaluation adapters."""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional

class BaseModelAdapter(ABC):
    """Abstract interface for LLM model adapters."""

    def __init__(self, model_name: str, config: Optional[Dict[str, Any]] = None):
        self.model_name = model_name
        self.config = config or {}

    @abstractmethod
    def generate(self, prompt: str, temperature: float = 0.0, max_tokens: int = 512) -> str:
        """Generate response text for given prompt."""
        pass
