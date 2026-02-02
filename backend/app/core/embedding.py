"""
Embedding Service
Supports Local (Ollama) and Cloud (OpenAI/Azure) providers.
"""
from typing import List, Optional
from abc import ABC, abstractmethod
import httpx


class EmbeddingProvider(ABC):
    """Abstract base for Embedding providers"""
    
    @abstractmethod
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        """
        Embed a batch of texts
        
        Args:
            texts: List of text strings
            
        Returns:
            List of vectors (float arrays)
        """
        pass
    
    @abstractmethod
    async def get_dimension(self) -> int:
        """Return the embedding dimension (e.g., 768, 1536)"""
        pass


class OllamaProvider(EmbeddingProvider):
    """Local Ollama Provider"""
    
    def __init__(self, base_url: str, model_name: str):
        self.base_url = base_url.rstrip('/')
        self.model_name = model_name
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        # Ollama API call
        url = f"{self.base_url}/api/embed"
        payload = {
            "model": self.model_name,
            "input": texts
        }
        
        response = await self.client.post(url, json=payload)
        response.raise_for_status()
        
        data = response.json()
        # Extract embeddings
        return data.get("embeddings", [])
    
    async def get_dimension(self) -> int:
        # Ollama typically returns 768 or 1024 for bge models
        # We can check this dynamically on first embed
        return 768  # Placeholder, should be dynamic


class OpenAIProvider(EmbeddingProvider):
    """Cloud OpenAI Provider"""
    
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1", model_name: str = "text-embedding-3-small"):
        self.api_key = api_key
        self.base_url = base_url
        self.model_name = model_name
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def embed_batch(self, texts: List[str]) -> List[List[float]]:
        headers = {"Authorization": f"Bearer {self.api_key}"}
        url = f"{self.base_url}/embeddings"
        
        payload = {
            "model": self.model_name,
            "input": texts
        }
        
        response = await self.client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        
        data = response.json()
        return [item["embedding"] for item in data.get("data", [])]
    
    async def get_dimension(self) -> int:
        return 1536  # text-embedding-3-small returns 1536


class EmbeddingService:
    """Service to manage Embedding operations"""
    
    def __init__(self, provider: EmbeddingProvider, cache_service=None):
        self.provider = provider
        self.cache = cache_service
    
    async def embed_documents(self, documents: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        Embed a list of document chunks in batches
        
        Args:
            documents: List of text chunks
            batch_size: Number of texts to process at once (optimizes for API)
            
        Returns:
            List of embedding vectors
        """
        all_embeddings = []
        
        # Process in batches
        for i in range(0, len(documents), batch_size):
            batch = documents[i:i + batch_size]
            
            # Check cache first (if cache is implemented)
            # embeddings = await self.cache.get_embedding_batch(batch)
            # if embeddings:
            #     all_embeddings.extend(embeddings)
            #     continue
            
            # If not cached, call provider
            embeddings = await self.provider.embed_batch(batch)
            all_embeddings.extend(embeddings)
        
        return all_embeddings
    
    async def embed_query(self, query: str) -> List[float]:
        """
        Embed a single user query
        
        Returns:
            Embedding vector
        """
        vectors = await self.provider.embed_batch([query])
        return vectors[0] if vectors else []
