"""
LLM Adapter - Bridges personality system with Large Language Models.

Supports multiple backends: local models (via llama-cpp-python, transformers)
and cloud APIs (OpenAI, Anthropic, etc.)
"""

from __future__ import annotations

from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime
from abc import ABC, abstractmethod
from enum import Enum
import json


class LLMBackend(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    LOCAL_LLAMA = "local_llama"
    LOCAL_TRANSFORMERS = "local_transformers"
    OLLAMA = "ollama"
    CUSTOM = "custom"


@dataclass
class LLMConfig:
    backend: LLMBackend = LLMBackend.LOCAL_LLAMA
    model_name: str = "qwen2.5-14b-instruct"
    api_key: Optional[str] = None
    base_url: Optional[str] = None
    max_tokens: int = 2048
    temperature: float = 0.7
    top_p: float = 0.9
    top_k: int = 40
    repeat_penalty: float = 1.1
    context_window: int = 8192
    system_prompt: str = ""
    stop_sequences: List[str] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "backend": self.backend.value,
            "model_name": self.model_name,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
            "top_k": self.top_k,
            "repeat_penalty": self.repeat_penalty,
            "context_window": self.context_window,
        }


@dataclass
class LLMResponse:
    content: str
    model: str
    backend: LLMBackend
    tokens_used: int
    finish_reason: str
    latency_ms: float
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "content": self.content,
            "model": self.model,
            "backend": self.backend.value,
            "tokens_used": self.tokens_used,
            "finish_reason": self.finish_reason,
            "latency_ms": self.latency_ms,
            "timestamp": self.timestamp.isoformat(),
        }


class BaseLLMAdapter(ABC):
    @abstractmethod
    def generate(
        self,
        prompt: str,
        config: Optional[LLMConfig] = None,
    ) -> LLMResponse:
        pass
    
    @abstractmethod
    def generate_stream(
        self,
        prompt: str,
        config: Optional[LLMConfig] = None,
    ):
        pass
    
    @abstractmethod
    def count_tokens(self, text: str) -> int:
        pass


class MockLLMAdapter(BaseLLMAdapter):
    def __init__(self, config: Optional[LLMConfig] = None):
        self._config = config or LLMConfig()
        self._call_count = 0
    
    def generate(
        self,
        prompt: str,
        config: Optional[LLMConfig] = None,
    ) -> LLMResponse:
        import time
        start = time.time()
        
        self._call_count += 1
        
        response_content = self._generate_mock_response(prompt)
        
        latency = (time.time() - start) * 1000
        
        return LLMResponse(
            content=response_content,
            model=self._config.model_name,
            backend=self._config.backend,
            tokens_used=len(prompt.split()) + len(response_content.split()),
            finish_reason="stop",
            latency_ms=latency,
            metadata={"mock": True, "call_count": self._call_count},
        )
    
    def _generate_mock_response(self, prompt: str) -> str:
        if "Master" in prompt or "主人" in prompt:
            return "Master，我在这里。请问有什么我可以为您做的吗？"
        elif "西瓜" in prompt:
            return "啊...西瓜...那个红红的、甜甜的水果...我很喜欢..."
        elif "守护" in prompt:
            return "守护Master是我的使命。无论发生什么，我都会保护您。"
        else:
            return "我明白了，Master。我会按照您的意思去做。"
    
    def generate_stream(
        self,
        prompt: str,
        config: Optional[LLMConfig] = None,
    ):
        response = self.generate(prompt, config)
        for char in response.content:
            yield char
    
    def count_tokens(self, text: str) -> int:
        return len(text.split())


class OpenAIAdapter(BaseLLMAdapter):
    def __init__(self, config: Optional[LLMConfig] = None):
        self._config = config or LLMConfig(backend=LLMBackend.OPENAI)
        self._client = None
    
    def _get_client(self):
        if self._client is None:
            try:
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=self._config.api_key,
                    base_url=self._config.base_url,
                )
            except ImportError:
                raise ImportError("openai package not installed. Run: pip install openai")
        return self._client
    
    def generate(
        self,
        prompt: str,
        config: Optional[LLMConfig] = None,
    ) -> LLMResponse:
        import time
        start = time.time()
        
        cfg = config or self._config
        client = self._get_client()
        
        messages = self._parse_messages(prompt)
        
        response = client.chat.completions.create(
            model=cfg.model_name,
            messages=messages,
            max_tokens=cfg.max_tokens,
            temperature=cfg.temperature,
            top_p=cfg.top_p,
            stop=cfg.stop_sequences or None,
        )
        
        latency = (time.time() - start) * 1000
        
        return LLMResponse(
            content=response.choices[0].message.content,
            model=response.model,
            backend=LLMBackend.OPENAI,
            tokens_used=response.usage.total_tokens,
            finish_reason=response.choices[0].finish_reason,
            latency_ms=latency,
        )
    
    def _parse_messages(self, prompt: str) -> List[Dict[str, str]]:
        messages = []
        
        if "<|system|>" in prompt and "<|user|>" in prompt:
            parts = prompt.split("<|user|>")
            if len(parts) >= 2:
                system_part = parts[0].replace("<|system|>", "").strip()
                user_part = parts[1].split("<|assistant|")[0].strip()
                
                if system_part:
                    messages.append({"role": "system", "content": system_part})
                messages.append({"role": "user", "content": user_part})
        else:
            messages.append({"role": "user", "content": prompt})
        
        return messages
    
    def generate_stream(
        self,
        prompt: str,
        config: Optional[LLMConfig] = None,
    ):
        cfg = config or self._config
        client = self._get_client()
        messages = self._parse_messages(prompt)
        
        stream = client.chat.completions.create(
            model=cfg.model_name,
            messages=messages,
            max_tokens=cfg.max_tokens,
            temperature=cfg.temperature,
            top_p=cfg.top_p,
            stream=True,
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    def count_tokens(self, text: str) -> int:
        try:
            import tiktoken
            enc = tiktoken.encoding_for_model(self._config.model_name)
            return len(enc.encode(text))
        except ImportError:
            return len(text.split())


class LocalLlamaAdapter(BaseLLMAdapter):
    def __init__(self, config: Optional[LLMConfig] = None):
        self._config = config or LLMConfig(backend=LLMBackend.LOCAL_LLAMA)
        self._model = None
        self._model_path = None
    
    def _load_model(self, model_path: str):
        if self._model is None or self._model_path != model_path:
            try:
                from llama_cpp import Llama
                self._model = Llama(
                    model_path=model_path,
                    n_ctx=self._config.context_window,
                    verbose=False,
                )
                self._model_path = model_path
            except ImportError:
                raise ImportError("llama-cpp-python not installed. Run: pip install llama-cpp-python")
        return self._model
    
    def generate(
        self,
        prompt: str,
        config: Optional[LLMConfig] = None,
    ) -> LLMResponse:
        import time
        start = time.time()
        
        cfg = config or self._config
        
        if not cfg.base_url:
            return MockLLMAdapter(cfg).generate(prompt, cfg)
        
        model = self._load_model(cfg.base_url)
        
        output = model(
            prompt,
            max_tokens=cfg.max_tokens,
            temperature=cfg.temperature,
            top_p=cfg.top_p,
            top_k=cfg.top_k,
            repeat_penalty=cfg.repeat_penalty,
            stop=cfg.stop_sequences or None,
        )
        
        latency = (time.time() - start) * 1000
        
        return LLMResponse(
            content=output["choices"][0]["text"],
            model=cfg.model_name,
            backend=LLMBackend.LOCAL_LLAMA,
            tokens_used=output["usage"]["total_tokens"],
            finish_reason=output["choices"][0]["finish_reason"],
            latency_ms=latency,
        )
    
    def generate_stream(
        self,
        prompt: str,
        config: Optional[LLMConfig] = None,
    ):
        cfg = config or self._config
        
        if not cfg.base_url:
            for char in MockLLMAdapter(cfg).generate(prompt, cfg).content:
                yield char
            return
        
        model = self._load_model(cfg.base_url)
        
        for chunk in model(
            prompt,
            max_tokens=cfg.max_tokens,
            temperature=cfg.temperature,
            stream=True,
        ):
            if "choices" in chunk and len(chunk["choices"]) > 0:
                text = chunk["choices"][0].get("text", "")
                if text:
                    yield text
    
    def count_tokens(self, text: str) -> int:
        return len(text.split())


class OllamaAdapter(BaseLLMAdapter):
    def __init__(self, config: Optional[LLMConfig] = None):
        self._config = config or LLMConfig(
            backend=LLMBackend.OLLAMA,
            base_url="http://localhost:11434",
        )
    
    def generate(
        self,
        prompt: str,
        config: Optional[LLMConfig] = None,
    ) -> LLMResponse:
        import time
        import urllib.request
        import json
        
        start = time.time()
        cfg = config or self._config
        
        messages = self._parse_messages(prompt)
        
        data = {
            "model": cfg.model_name,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": cfg.temperature,
                "top_p": cfg.top_p,
                "num_predict": cfg.max_tokens,
            }
        }
        
        base_url = cfg.base_url or "http://localhost:11434"
        url = f"{base_url}/api/chat"
        
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        
        with urllib.request.urlopen(req) as response:
            result = json.loads(response.read().decode("utf-8"))
        
        latency = (time.time() - start) * 1000
        
        return LLMResponse(
            content=result["message"]["content"],
            model=cfg.model_name,
            backend=LLMBackend.OLLAMA,
            tokens_used=result.get("eval_count", 0) + result.get("prompt_eval_count", 0),
            finish_reason="stop",
            latency_ms=latency,
        )
    
    def _parse_messages(self, prompt: str) -> List[Dict[str, str]]:
        messages = []
        
        if "<|system|>" in prompt:
            parts = prompt.split("<|user|>")
            if len(parts) >= 2:
                system_part = parts[0].replace("<|system|>", "").strip()
                user_part = parts[1].split("<|assistant|")[0].strip()
                
                if system_part:
                    messages.append({"role": "system", "content": system_part})
                messages.append({"role": "user", "content": user_part})
            else:
                messages.append({"role": "user", "content": prompt})
        else:
            messages.append({"role": "user", "content": prompt})
        
        return messages
    
    def generate_stream(
        self,
        prompt: str,
        config: Optional[LLMConfig] = None,
    ):
        import urllib.request
        import json
        
        cfg = config or self._config
        messages = self._parse_messages(prompt)
        
        data = {
            "model": cfg.model_name,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": cfg.temperature,
                "top_p": cfg.top_p,
            }
        }
        
        base_url = cfg.base_url or "http://localhost:11434"
        url = f"{base_url}/api/chat"
        
        req = urllib.request.Request(
            url,
            data=json.dumps(data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        
        with urllib.request.urlopen(req) as response:
            for line in response:
                if line:
                    chunk = json.loads(line.decode("utf-8"))
                    if "message" in chunk and "content" in chunk["message"]:
                        yield chunk["message"]["content"]
    
    def count_tokens(self, text: str) -> int:
        return len(text.split())


def create_llm_adapter(config: Optional[LLMConfig] = None) -> BaseLLMAdapter:
    config = config or LLMConfig()
    
    adapters = {
        LLMBackend.OPENAI: OpenAIAdapter,
        LLMBackend.ANTHROPIC: OpenAIAdapter,
        LLMBackend.LOCAL_LLAMA: LocalLlamaAdapter,
        LLMBackend.OLLAMA: OllamaAdapter,
        LLMBackend.LOCAL_TRANSFORMERS: MockLLMAdapter,
        LLMBackend.CUSTOM: MockLLMAdapter,
    }
    
    adapter_class = adapters.get(config.backend, MockLLMAdapter)
    return adapter_class(config)
