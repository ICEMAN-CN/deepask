"""
Configuration API
Manages LLM, Embedding, and RAG strategy configuration per tenant.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Optional, Dict
from sqlalchemy.orm import Session
from app.models.base import Tenant, TenantConfig
from app.services.ConfigService import ConfigService
from app.database import get_db

router = APIRouter()


# Request DTOs
class EmbeddingConfigDTO(BaseModel):
    provider: str = Field(..., description="Provider: local, openai, azure")
    base_url: str = Field(..., description="Base URL for provider")
    model_name: str = Field(..., description="Model name")
    api_key: Optional[str] = Field(None, description="API Key (if cloud)")


class LLMConfigDTO(BaseModel):
    provider: str = Field(..., description="Provider: local, openai, anthropic")
    base_url: str = Field(..., description="Base URL for provider")
    model_name: str = Field(..., description="Model name")
    api_key: Optional[str] = Field(None, description="API Key (if cloud)")


class RAGStrategyDTO(BaseModel):
    enable_hybrid_search: bool = Field(True, description="Enable Hybrid Search (Vector + Keyword)")
    enable_reranking: bool = Field(False, description="Enable LLM-based Reranking")
    top_k: int = Field(5, description="Top-K retrieval count")
    rerank_score_weight: float = Field(0.5, description="Weight for Hybrid RRF (0.0-1.0)")


class ConfigDTO(BaseModel):
    tenant_id: str
    name: Optional[str] = None
    logo_url: Optional[str] = None
    embedding: Optional[EmbeddingConfigDTO] = None
    llm: Optional[LLMConfigDTO] = None
    rag_strategy: Optional[RAGStrategyDTO] = None


# Response DTOs
class TenantConfigResponseDTO(BaseModel):
    tenant_id: str
    name: str
    config: ConfigDTO


class ConnectionTestResponseDTO(BaseModel):
    status: str  # "success" or "error"
    message: str
    details: Optional[Dict] = None


# Helper
async def _validate_config(config_dto: ConfigDTO):
    """Validate configuration logic"""
    if not config_dto.embedding and not config_dto.llm:
        raise HTTPException(status_code=400, detail="At least one provider must be configured")
    
    if config_dto.embedding and config_dto.embedding.provider == "openai":
        if not config_dto.embedding.api_key:
            raise HTTPException(status_code=400, detail="OpenAI API Key is required")


@router.get("/api/v1/config/tenants")
async def list_tenants(db: Session = Depends(get_db)):
    """List all tenants (for management)"""
    tenants = db.query(Tenant).all()
    return {"tenants": tenants}


@router.get("/api/v1/config/{tenant_id}")
async def get_config(tenant_id: str, db: Session = Depends(get_db)):
    """Get specific tenant configuration"""
    config_service = ConfigService(db)
    
    config_dto = config_service.get_config(tenant_id)
    
    return TenantConfigResponseDTO(
        tenant_id=tenant_id,
        name=config_dto.name if config_dto else "Unknown",
        config=config_dto
    )


@router.post("/api/v1/config/{tenant_id}")
async def update_config(tenant_id: str, config: ConfigDTO, db: Session = Depends(get_db)):
    """
    Update tenant configuration
    This triggers a hot-reload in services if implemented.
    """
    config_service = ConfigService(db)
    
    # Validation
    await _validate_config(config)
    
    # Save to Database
    success = config_service.update_config(tenant_id, config)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to update configuration")
    
    return {"status": "ok", "message": "Configuration updated successfully"}


@router.post("/api/v1/config/{tenant_id}/test-embedding")
async def test_embedding(tenant_id: str, config: EmbeddingConfigDTO, db: Session = Depends(get_db)):
    """Test embedding provider connection"""
    config_service = ConfigService(db)
    
    result = config_service.test_connection(tenant_id, "embedding", {
        "provider": config.provider,
        "base_url": config.base_url,
        "model_name": config.model_name,
        "api_key": config.api_key
    })
    
    return ConnectionTestResponseDTO(**result)


@router.post("/api/v1/config/{tenant_id}/test-llm")
async def test_llm(tenant_id: str, config: LLMConfigDTO, db: Session = Depends(get_db)):
    """Test LLM provider connection"""
    config_service = ConfigService(db)
    
    result = config_service.test_connection(tenant_id, "llm", {
        "provider": config.provider,
        "base_url": config.base_url,
        "model_name": config.model_name,
        "api_key": config.api_key
    })
    
    return ConnectionTestResponseDTO(**result)
