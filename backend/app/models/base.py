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
    logo_url = Column(String, nullable=True)
    prompt_templates = Column(JSON, nullable=True)  # Custom prompt templates
    api_keys = Column(JSON, nullable=True)  # Encrypted storage
    embedding_config = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Document(Base):
    """
    Universal Document Model
    Supports Books, Games, Legal Documents, Inventory Items, etc.
    """
    __tablename__ = "documents"

    id = Column(String, primary_key=True, index=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    metadata = Column(JSON, nullable=True)  # Flexible schema per business type
    embedding = Column(String)  # pgvector vector (stored as string/array)
    source_type = Column(String, index=True)  # "book", "legal", "game", "inventory"
    content_hash = Column(String, index=True)  # SHA256 for deduplication
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    tenant = relationship("Tenant", back_populates="documents")


class ChatSession(Base):
    """Multi-round conversation session"""
    __tablename__ = "chat_sessions"

    id = Column(String, primary_key=True, index=True)
    tenant_id = Column(String, ForeignKey("tenants.id"), index=True)
    title = Column(String, nullable=True)  # Optional session title
    messages = Column(JSON, nullable=True)  # List of message objects
    summary = Column(Text, nullable=True)  # Conversation summary
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    tenant = relationship("Tenant", back_populates="sessions")
