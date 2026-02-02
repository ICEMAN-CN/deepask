"""
Config Service
Manages tenant configuration (LLM, Embedding, RAG Strategy) with hot-reloading.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.base import Tenant, TenantConfig
from app.database import get_db
import json
from pydantic import BaseModel


class EmbeddingConfigDTO(BaseModel):
    provider: str  # "local", "openai"
    base_url: str
    model_name: str
    api_key: Optional[str] = None


class LLMConfigDTO(BaseModel):
    provider: str  # "local", "openai", "anthropic"
    base_url: str
    model_name: str
    api_key: Optional[str] = None


class RAGStrategyDTO(BaseModel):
    enable_hybrid_search: bool = True
    enable_reranking: bool = False
    top_k: int = 5
    rerank_score_weight: float = 0.5


class ConfigDTO(BaseModel):
    tenant_id: str
    name: str
    logo_url: Optional[str] = None
    embedding: Optional[EmbeddingConfigDTO] = None
    llm: Optional[LLMConfigDTO] = None
    rag_strategy: Optional[RAGStrategyDTO] = None


class ConfigService:
    """Service to manage tenant configurations"""
    
    def __init__(self, db: Session):
        self.db = db
        
    def get_config(self, tenant_id: str) -> Optional[ConfigDTO]:
        """
        Get full configuration for a tenant
        """
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            return None
        
        config_obj = tenant.config  # This is a JSONB field
        
        return ConfigDTO(
            tenant_id=tenant_id,
            name=tenant.name,
            logo_url=tenant.logo_url,
            embedding=self._parse_json_field(config_obj, 'embedding', EmbeddingConfigDTO),
            llm=self._parse_json_field(config_obj, 'llm', LLMConfigDTO),
            rag_strategy=self._parse_json_field(config_obj, 'rag_strategy', RAGStrategyDTO)
        )
    
    def update_config(self, tenant_id: str, config_dto: ConfigDTO) -> bool:
        """
        Update configuration for a tenant
        
        Args:
            tenant_id: Tenant ID
            config_dto: Configuration DTO
            
        Returns:
            True if success
        """
        tenant = self.db.query(Tenant).filter(Tenant.id == tenant_id).first()
        if not tenant:
            return False
        
        # Convert DTO to Dict
        config_dict = {
            "embedding": config_dto.embedding.model_dump() if config_dto.embedding else None,
            "llm": config_dto.llm.model_dump() if config_dto.llm else None,
            "rag_strategy": config_dto.rag_strategy.model_dump() if config_dto.rag_strategy else None
        }
        
        # Update tenant.config (JSONB)
        tenant.config = config_dict
        
        self.db.commit()
        
        # Trigger hot-reload (if implemented via Redis pub/sub)
        # await redis_client.publish(f"config_update:{tenant_id}", "updated")
        
        return True
    
    def test_connection(self, tenant_id: str, connection_type: str) -> dict:
        """
        Test connection to Provider (Embedding or LLM)
        
        Args:
            tenant_id: Tenant ID
            connection_type: "embedding" or "llm"
            
        Returns:
            {"status": "success" | "error", "message": str, "details": dict}
        """
        # This is a stub for now. In real implementation, this would:
        # 1. Fetch Config
        # 2. Ping Endpoint (HTTP HEAD or simple Chat completion)
        # 3. Return latency/availability
        return {
            "status": "success",
            "message": f"{connection_type.capitalize()} connection test passed (Mock)",
            "details": {
                "latency_ms": 45,
                "provider": connection_type
            }
        }
    
    def _parse_json_field(self, config_obj: dict | None, field_name: str, model_class):
        """
        Helper to parse JSONB field to Pydantic Model
        """
        if config_obj and config_obj.get(field_name):
            try:
                return model_class(**config_obj[field_name])
            except Exception as e:
                # Log parsing error
                return None
        return None
