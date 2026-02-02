"""
DeepAsk Configuration
Supports multi-tenant, model switching, and environment-based settings.
"""
from typing import List, Optional
from pydantic_settings import BaseSettings, Settings


class AppSettings(BaseSettings):
    # Application
    APP_NAME: str = "DeepAsk"
    APP_VERSION: str = "2.1.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"

    # Database (PostgreSQL + pgvector)
    DATABASE_URL: str = "postgresql://deepask:deepask@localhost:5432/deepask"

    # Cache (Redis)
    REDIS_URL: str = "redis://localhost:6379/0"

    # Task Queue (Celery)
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"

    # LLM Configuration (Switchable)
    CHAT_MODEL_PROVIDER: str = "local"  # Options: local, openai, anthropic, azure
    CHAT_BASE_URL: str = "http://localhost:11434/v1"  # Ollama or OpenAI Base URL
    CHAT_MODEL_NAME: str = "qwen2.5:7b"
    CHAT_API_KEY: Optional[str] = None  # Required for cloud providers

    # Embedding Configuration (Switchable)
    EMBEDDING_MODEL_PROVIDER: str = "local"  # Options: local, openai, azure
    EMBEDDING_BASE_URL: str = "http://localhost:11434/api/embed"  # Ollama or OpenAI Endpoint
    EMBEDDING_MODEL_NAME: str = "bge-m3"
    EMBEDDING_API_KEY: Optional[str] = None

    # RAG Configuration
    RAG_TOP_K: int = 5
    RAG_CHUNK_SIZE: int = 500
    RAG_CHUNK_OVERLAP: int = 50
    ENABLE_HYBRID_SEARCH: bool = True
    ENABLE_RERANKING: bool = True

    # Session & Caching
    SESSION_TTL_SECONDS: int = 86400  # 24 hours
    EMBEDDING_CACHE_TTL_SECONDS: int = 2592000  # 30 days

    # CORS (for Frontend)
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

settings = AppSettings()
