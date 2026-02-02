"""
LLM Service
Manages LLM providers (Ollama, OpenAI, Azure) with streaming support.
"""
from typing import List, Optional, AsyncGenerator
from abc import ABC, abstractmethod
import httpx
import os


class LLMProvider(ABC):
    """Abstract base for LLM Providers"""
    
    @abstractmethod
    async def chat_stream(self, messages: List[dict]) -> AsyncGenerator[str, None]:
        """
        Stream chat completion
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            
        Yields:
            Chunks of text (str)
        """
        pass
    
    @abstractmethod
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Embed a batch of texts
        
        Args:
            texts: List of text strings
            
        Returns:
            List of embedding vectors
        """
        pass


class OllamaProvider(LLMProvider):
    """Local Ollama Provider"""
    
    def __init__(self, base_url: str = "http://localhost:11434", model_name: str = "qwen2.5:7b"):
        self.base_url = base_url.rstrip('/')
        self.model_name = model_name
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def chat_stream(self, messages: List[dict]) -> AsyncGenerator[str, None]:
        """Ollama Chat API with Streaming"""
        url = f"{self.base_url}/api/chat"
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": True
        }
        
        async with self.client.stream("POST", url, json=payload) as response:
            # Ollama returns line-by-line JSON
            async for line in response.aiter_lines():
                if not line:
                    yield None
                continue
                
                try:
                    data = json.loads(line)
                    content = data.get("message", {}).get("content", "")
                    if content:
                        yield content
                except json.JSONDecodeError:
                    continue
    
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Ollama Embedding API"""
        url = f"{self.base_url}/api/embed"
        payload = {
            "model": self.model_name,
            "input": texts
        }
        
        response = await self.client.post(url, json=payload)
        response.raise_for_status()
        
        data = response.json()
        # Ollama returns embeddings in a list
        return [item.get("embedding", []) for item in data.get("embeddings", [])]


class OpenAIProvider(LLMProvider):
    """Cloud OpenAI Provider"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1", model_name: str = "gpt-3.5-turbo"):
        self.api_key = api_key
        self.base_url = base_url.rstrip('/')
        self.model_name = model_name
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def chat_stream(self, messages: List[dict]) -> AsyncGenerator[str, None]:
        """OpenAI Chat API with Streaming"""
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": self.model_name,
            "messages": messages,
            "stream": True
        }
        
        async with self.client.stream("POST", url, headers=headers, json=payload) as response:
            async for line in response.aiter_lines():
                if not line:
                    yield None
                    continue
                    
                # OpenAI sends SSE: data: {...}
                if line.startswith("data: "):
                    line = line[6:]
                    data = json.loads(line)
                    delta = data.get("choices", [{}])[0].get("delta", {}).get("content", "")
                    if delta:
                        yield delta
    
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """OpenAI Embedding API"""
        url = f"{self.base_url}/embeddings"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": "text-embedding-3-small",
            "input": texts
        }
        
        response = await self.client.post(url, headers=headers, json=payload)
        response.raise_for_status()
        
        data = response.json()
        return [item.get("embedding", []) for item in data.get("data", [])]


class LLMService:
    """Service to manage LLM provider switching and streaming"""
    
    def __init__(self, provider_type: str = "local", config: dict = {}):
        self.provider_type = provider_type
        self.config = config
        self.provider = None
        
        if provider_type == "local":
            self.provider = OllamaProvider(
                base_url=config.get("CHAT_BASE_URL", "http://localhost:11434"),
                model_name=config.get("CHAT_MODEL_NAME", "qwen2.5:7b")
            )
        elif provider_type == "openai":
            self.provider = OpenAIProvider(
                api_key=config.get("CHAT_API_KEY"),
                base_url=config.get("CHAT_BASE_URL"),
                model_name=config.get("CHAT_MODEL_NAME", "gpt-3.5-turbo")
            )
        else:
            raise ValueError(f"Unsupported provider: {provider_type}")
    
    async def chat_stream(self, messages: List[dict]) -> AsyncGenerator[str, None]:
        """Stream chat completion using configured provider"""
        return await self.provider.chat_stream(messages)
    
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """Batch embed texts"""
        return await self.provider.embed_batch(texts)
    
    def get_dimension(self) -> int:
        """Get embedding dimension based on provider"""
        if self.provider_type == "local":
            return 768  # Ollama bge-m3 usually 768
        elif self.provider_type == "openai":
            return 1536  # OpenAI text-embedding-3-small
        return 768
