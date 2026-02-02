"""
Base Models for DeepAsk
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
from datetime import datetime


class Tenant(Base):
    """Multi-tenant model for SaaS"""
    __tablename__ = "tenants"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False)
    logo_url = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # One-to-One relationship with Config
    config = relationship("TenantConfig", back_populates="tenant", uselist=False)


class TenantConfig(Base):
    """Tenant-specific configuration (Provider settings, RAG strategy)"""
    __tablename__ = "tenant_configs"

    id = Column(String, primary_key=True, index=True)
    tenant_id = Column(String, ForeignKey("tenants.id", ondelete="CASCADE"), index=True)
    
    # Embedding Provider Config
    embedding_provider = Column(String, nullable=False)  # "local", "openai", "azure"
    embedding_base_url = Column(String, nullable=True)
    embedding_model_name = Column(String, nullable=True)
    embedding_api_key = Column(String, nullable=True)
    
    # LLM Provider Config
    llm_provider = Column(String, nullable=False)  # "local", "openai", "anthropic", "azure"
    llm_base_url = Column(String, nullable=True)
    llm_model_name = Column(String, nullable=True)
    llm_api_key = Column(String, nullable=True)
    
    # RAG Strategy Config
    enable_hybrid_search = Column(Boolean, default=True)
    enable_reranking = Column(Boolean, default=False)
    rerank_score_weight = Column(Float, default=0.5)  # Weight for Hybrid RRF or Reranker
    
    # Prompt Engineering Config
    default_system_prompt = Column(Text, nullable=True)
    
    # Chunking Config
    chunk_size = Column(Integer, default=500)
    chunk_overlap = Column(Integer, default=50)
    
    # Retrieval Config
    top_k = Column(Integer, default=5)
    max_tokens = Column(Integer, default=2000)
    
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    tenant = relationship("Tenant", back_populates="config")


class Document(Base):
    """
    Universal Document Model
    Supports Books, Games, Legal Documents, Inventory Items, etc.
    """
    __tablename__ = "documents"

    id = Column(String, primary_key=True, index=True)
    tenant_id = Column(String, ForeignKey("tenants.id", ondelete="CASCADE"), index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    metadata = Column(JSON, nullable=True)
    embedding = Column(String, nullable=True)  # pgvector vector stored as string/array
    source_type = Column(String, index=True)  # "book", "legal", "game", "inventory"
    content_hash = Column(String, index=True)  # SHA256 for deduplication
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    tenant = relationship("Tenant", back_populates="documents")


class ChatSession(Base):
    """Multi-round conversation session"""
    __tablename__ = "chat_sessions"

    id = Column(String, primary_key=True, index=True)
    tenant_id = Column(String, ForeignKey("tenants.id", ondelete="CASCADE"), index=True)
    title = Column(String, nullable=True)
    messages = Column(JSON, nullable=True)  # List of message objects
    summary = Column(Text, nullable=True)  # Conversation summary for context compression
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    tenant = relationship("Tenant", back_populates="sessions")
