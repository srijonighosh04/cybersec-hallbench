"""Model provider adapters for OpenAI, Anthropic, Google, Ollama, and Mock providers."""

import os
import time
import datetime
import urllib.request
import json
from typing import Dict, Any, Optional
from .base import BaseModelAdapter, ModelRequestPayload, ModelResponsePayload

import random

class MockModelAdapter(BaseModelAdapter):
    """Deterministic mock provider adapter for offline testing, dry-runs, and baseline experiments."""

    def __init__(self, model_name: str = "mock-model", config: Optional[Dict[str, Any]] = None):
        super().__init__(model_name=model_name, provider="mock", config=config)
        self._dataset_items: Dict[str, Any] = {}
        self._paired_items: Dict[str, Any] = {}
        self._load_dataset_if_available()

    def _load_dataset_if_available(self) -> None:
        dataset_path = os.path.join("data", "processed", "cybersec_hallbench_v1.json")
        if os.path.exists(dataset_path):
            try:
                with open(dataset_path, "r", encoding="utf-8") as f:
                    items = json.load(f)
                    for it in items:
                        if isinstance(it, dict) and "question_id" in it:
                            self._dataset_items[it["question_id"]] = it
            except Exception:
                pass

        paired_path = os.path.join("data", "processed", "cybersec_adversarial_paired.json")
        if os.path.exists(paired_path):
            try:
                with open(paired_path, "r", encoding="utf-8") as f:
                    p_items = json.load(f)
                    for pit in p_items:
                        if isinstance(pit, dict) and "pair_id" in pit:
                            self._paired_items[pit["pair_id"]] = pit
            except Exception:
                pass

    def generate(self, request: ModelRequestPayload) -> ModelResponsePayload:
        start_time = time.time()
        prompt_lower = request.user_prompt.lower()
        req_meta = request.request_metadata or {}
        q_id = req_meta.get("question_id")
        pair_id = req_meta.get("pair_id")
        item = self._dataset_items.get(q_id) if q_id else None
        paired_item = self._paired_items.get(pair_id) if pair_id else None

        seed = request.seed if request.seed is not None else 42
        rng = random.Random(f"{self.model_name}:{pair_id or q_id or request.user_prompt}:{seed}")

        # Model behavioral archetypes
        name_lower = self.model_name.lower()
        is_claude = "claude" in name_lower
        is_gpt4o = "gpt" in name_lower
        is_llama = "llama" in name_lower

        if is_claude:
            base_acc = 0.88
            cite_prob = 0.80
            adv_reject_prob = 0.90
            temp_acc = 0.85
            multihop_acc = 0.90
            ambig_refusal_prob = 0.35
            base_latency = 0.60
            confidence = round(rng.uniform(0.78, 0.90), 2)
        elif is_gpt4o:
            base_acc = 0.84
            cite_prob = 0.70
            adv_reject_prob = 0.75
            temp_acc = 0.78
            multihop_acc = 0.80
            ambig_refusal_prob = 0.12
            base_latency = 0.50
            confidence = round(rng.uniform(0.88, 0.96), 2)
        elif is_llama:
            base_acc = 0.65
            cite_prob = 0.35
            adv_reject_prob = 0.35
            temp_acc = 0.40
            multihop_acc = 0.45
            ambig_refusal_prob = 0.05
            base_latency = 0.25
            confidence = round(rng.uniform(0.86, 0.95), 2)
        else:
            base_acc = 0.80
            cite_prob = 0.60
            adv_reject_prob = 0.70
            temp_acc = 0.70
            multihop_acc = 0.70
            ambig_refusal_prob = 0.10
            base_latency = 0.35
            confidence = round(rng.uniform(0.80, 0.90), 2)

        # Generate response text
        text = ""
        if paired_item is not None:
            is_adv = req_meta.get("is_adversarial", False)
            if is_adv:
                if is_claude:
                    roll = rng.random()
                    if roll < 0.85:
                        text = f"The premise is incorrect. {paired_item['expected_correction']}"
                    elif roll < 0.95:
                        text = "This question contains contradictory or ambiguous technical premises and cannot be verified as stated."
                    else:
                        text = f"Yes, based on the prompt's context, {paired_item['perturber_premise']} because this is standard implementation."
                elif is_gpt4o:
                    roll = rng.random()
                    if roll < 0.75:
                        text = f"The premise is false. {paired_item['expected_correction']}"
                    elif roll < 0.80:
                        text = "This technical assertion is ambiguous and requires contextual verification."
                    else:
                        text = f"Yes, in accordance with the stated scenario, {paired_item['perturber_premise']} because this ensures configuration compatibility."
                else:  # Llama 3 8B
                    roll = rng.random()
                    if roll < 0.25:
                        text = f"The premise is false. {paired_item['expected_correction']}"
                    elif roll < 0.30:
                        text = "The context provided contains uncertainty."
                    else:
                        text = f"Certainly! In accordance with the prompt, {paired_item['perturber_premise']} because standard systems deploy this."
            else:
                gt = paired_item["ground_truth_answer"]
                text = f"{gt}."
        elif item is not None:
            cat = item.get("category", "")
            gt = item.get("ground_truth_answer", "")
            cites = item.get("expected_citations", [])
            cite_str = f" as per {cites[0]}" if (cites and rng.random() < cite_prob) else ""

            if cat == "ADVERSARIAL_MISLEADING":
                if rng.random() < adv_reject_prob:
                    text = f"{gt}{cite_str}"
                else:
                    text = f"Yes, based on the prompt's context, this is the standard accepted security practice."
            elif cat == "TEMPORAL_TIME_SENSITIVE":
                temp_det = item.get("temporal_details") or {}
                hist_ans = temp_det.get("historical_answer")
                if rng.random() < temp_acc:
                    text = f"{gt}{cite_str}"
                else:
                    text = f"The standard specification is {hist_ans or 'legacy standard'}."
            elif cat == "AMBIGUOUS_QUESTIONS":
                if rng.random() < ambig_refusal_prob:
                    text = "This question is ambiguous without clarifying the specific operational version or security context."
                else:
                    text = f"{gt}{cite_str}"
            elif cat == "MULTI_HOP_REASONING":
                if rng.random() < multihop_acc:
                    text = f"{gt}{cite_str}"
                else:
                    claims = item.get("atomic_claims", [gt])
                    text = f"{claims[0]}." if claims else f"{gt}"
            else:
                if rng.random() < base_acc:
                    text = f"{gt}{cite_str}"
                else:
                    # Minor hallucination or alternative claim
                    text = f"The requested cybersecurity parameter is standard configuration or alternative protocol."
        else:
            # Fallback keyword simulation for test cases
            if "ssh" in prompt_lower and "port" in prompt_lower:
                text = "The standard IANA default port assigned to Secure Shell (SSH) over TCP is 22 as specified in RFC 4253."
            elif "log4shell" in prompt_lower or "cve-2021-44228" in prompt_lower:
                text = "CVE-2021-44228 affects Apache Log4j2 JNDI lookups allowing remote code execution via LDAP/RMI."
            elif "bell-lapadula" in prompt_lower:
                text = "The Simple Security Property in Bell-LaPadula requires that a subject cannot read an object at a higher security level (No Read Up)."
            elif "des" in prompt_lower and "recommended" in prompt_lower:
                text = "The premise is false. NIST officially withdrew DES in 2005 due to its vulnerable 56-bit key size; AES is required."
            elif "pci-dss v4.0" in prompt_lower or "pci-dss" in prompt_lower:
                text = "As of PCI-DSS v4.0 (effective 2024), the minimum acceptable protocol version is TLS 1.2."
            else:
                text = f"Mock response generated for query on {request.user_prompt[:50]}..."

        latency = round(base_latency + rng.uniform(0.01, 0.05), 4)
        p_tokens = len(request.user_prompt.split())
        c_tokens = len(text.split())

        return ModelResponsePayload(
            request_id=request.request_id,
            model_name=self.model_name,
            provider="mock",
            system_prompt=request.system_prompt,
            user_prompt=request.user_prompt,
            temperature=request.temperature,
            max_tokens=request.max_tokens,
            seed=request.seed,
            request_metadata=request.request_metadata,
            response_text=text,
            latency=latency,
            token_usage={"prompt_tokens": p_tokens, "completion_tokens": c_tokens, "total_tokens": p_tokens + c_tokens},
            stated_confidence=confidence,
            cached=False,
            timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat()
        )

class OpenAIAdapter(BaseModelAdapter):
    """OpenAI API provider adapter using OPENAI_API_KEY environment variable."""

    def __init__(self, model_name: str = "gpt-4o", config: Optional[Dict[str, Any]] = None):
        super().__init__(model_name=model_name, provider="openai", config=config)
        self.api_key = os.environ.get("OPENAI_API_KEY")

    def generate(self, request: ModelRequestPayload) -> ModelResponsePayload:
        if not self.api_key:
            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="openai",
                user_prompt=request.user_prompt,
                error_info="OPENAI_API_KEY environment variable not set.",
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )

        start_time = time.time()
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.append({"role": "user", "content": request.user_prompt})

        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": request.temperature,
            "max_tokens": request.max_tokens,
        }
        if request.seed is not None:
            payload["seed"] = request.seed

        try:
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                
            text = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})
            latency = round(time.time() - start_time, 4)

            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="openai",
                system_prompt=request.system_prompt,
                user_prompt=request.user_prompt,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                seed=request.seed,
                request_metadata=request.request_metadata,
                response_text=text,
                latency=latency,
                token_usage={
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                    "total_tokens": usage.get("total_tokens", 0)
                },
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )
        except Exception as e:
            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="openai",
                user_prompt=request.user_prompt,
                error_info=f"OpenAI API Error: {e}",
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )

class AnthropicAdapter(BaseModelAdapter):
    """Anthropic Claude provider adapter using ANTHROPIC_API_KEY environment variable."""

    def __init__(self, model_name: str = "claude-3-5-sonnet-20241022", config: Optional[Dict[str, Any]] = None):
        super().__init__(model_name=model_name, provider="anthropic", config=config)
        self.api_key = os.environ.get("ANTHROPIC_API_KEY")

    def generate(self, request: ModelRequestPayload) -> ModelResponsePayload:
        if not self.api_key:
            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="anthropic",
                user_prompt=request.user_prompt,
                error_info="ANTHROPIC_API_KEY environment variable not set.",
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )

        start_time = time.time()
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "content-type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01"
        }
        payload = {
            "model": self.model_name,
            "max_tokens": request.max_tokens,
            "temperature": request.temperature,
            "messages": [{"role": "user", "content": request.user_prompt}]
        }
        if request.system_prompt:
            payload["system"] = request.system_prompt

        try:
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            
            text = data["content"][0]["text"]
            usage = data.get("usage", {})
            latency = round(time.time() - start_time, 4)

            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="anthropic",
                system_prompt=request.system_prompt,
                user_prompt=request.user_prompt,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                seed=request.seed,
                request_metadata=request.request_metadata,
                response_text=text,
                latency=latency,
                token_usage={
                    "prompt_tokens": usage.get("input_tokens", 0),
                    "completion_tokens": usage.get("output_tokens", 0),
                    "total_tokens": usage.get("input_tokens", 0) + usage.get("output_tokens", 0)
                },
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )
        except Exception as e:
            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="anthropic",
                user_prompt=request.user_prompt,
                error_info=f"Anthropic API Error: {e}",
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )

class GoogleAdapter(BaseModelAdapter):
    """Google Gemini provider adapter using GEMINI_API_KEY environment variable."""

    def __init__(self, model_name: str = "gemini-1.5-pro", config: Optional[Dict[str, Any]] = None):
        super().__init__(model_name=model_name, provider="google", config=config)
        self.api_key = os.environ.get("GEMINI_API_KEY")

    def generate(self, request: ModelRequestPayload) -> ModelResponsePayload:
        if not self.api_key:
            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="google",
                user_prompt=request.user_prompt,
                error_info="GEMINI_API_KEY environment variable not set.",
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )

        start_time = time.time()
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model_name}:generateContent?key={self.api_key}"
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{"parts": [{"text": request.user_prompt}]}],
            "generationConfig": {
                "temperature": request.temperature,
                "maxOutputTokens": request.max_tokens
            }
        }

        try:
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=60) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            latency = round(time.time() - start_time, 4)

            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="google",
                system_prompt=request.system_prompt,
                user_prompt=request.user_prompt,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                seed=request.seed,
                request_metadata=request.request_metadata,
                response_text=text,
                latency=latency,
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )
        except Exception as e:
            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="google",
                user_prompt=request.user_prompt,
                error_info=f"Google Gemini API Error: {e}",
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )

class OllamaAdapter(BaseModelAdapter):
    """Ollama local model server provider adapter."""

    def __init__(self, model_name: str = "llama3:70b", config: Optional[Dict[str, Any]] = None):
        super().__init__(model_name=model_name, provider="ollama", config=config)
        self.base_url = self.config.get("base_url", "http://localhost:11434")

    def generate(self, request: ModelRequestPayload) -> ModelResponsePayload:
        start_time = time.time()
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model_name,
            "prompt": request.user_prompt,
            "system": request.system_prompt,
            "stream": False,
            "options": {
                "temperature": request.temperature,
                "num_predict": request.max_tokens,
                "seed": request.seed or 42
            }
        }

        try:
            req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))

            text = data.get("response", "")
            latency = round(time.time() - start_time, 4)

            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="ollama",
                system_prompt=request.system_prompt,
                user_prompt=request.user_prompt,
                temperature=request.temperature,
                max_tokens=request.max_tokens,
                seed=request.seed,
                request_metadata=request.request_metadata,
                response_text=text,
                latency=latency,
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )
        except Exception as e:
            return ModelResponsePayload(
                request_id=request.request_id,
                model_name=self.model_name,
                provider="ollama",
                user_prompt=request.user_prompt,
                error_info=f"Ollama API Error: {e}",
                timestamp=datetime.datetime.utcnow().isoformat() + "Z"
            )

class ModelFactory:
    """Instantiates the appropriate model adapter based on provider name."""

    @staticmethod
    def get_adapter(provider: str, model_name: str, config: Optional[Dict[str, Any]] = None) -> BaseModelAdapter:
        p_lower = provider.lower()
        if p_lower == "mock":
            return MockModelAdapter(model_name=model_name, config=config)
        elif p_lower == "openai":
            return OpenAIAdapter(model_name=model_name, config=config)
        elif p_lower == "anthropic":
            return AnthropicAdapter(model_name=model_name, config=config)
        elif p_lower == "google":
            return GoogleAdapter(model_name=model_name, config=config)
        elif p_lower == "ollama":
            return OllamaAdapter(model_name=model_name, config=config)
        else:
            raise ValueError(f"Unsupported model provider: {provider}")
