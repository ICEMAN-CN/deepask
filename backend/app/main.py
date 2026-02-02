"""
DeepAsk Backend Entry Point
FastAPI application with health check, RAG endpoints and data ingestion.
"""
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi import UploadFile
from app.config import settings
from app.database import engine, Base, get_db
from sqlalchemy.orm import Session

# Import Services
from app.adapters.local_adapter import LocalAdapter
from app.core.memory import MemoryManager
from app.core.cache import CacheLayer

# Import API Routers
from app.api.v1 import chat

# Create all tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    """Health Check Endpoint"""
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION
    }


@app.get("/api/v1/tenants")
def list_tenants(db: Session = Depends(get_db)):
    """List all tenants (for management)"""
    from app.models.base import Tenant
    tenants = db.query(Tenant).all()
    return {"tenants": tenants}


@app.post("/api/v1/ingest/file")
async def ingest_file(
    file: UploadFile,
    tenant_id: str,
    source_type: str,
    db: Session = Depends(get_db)
):
    """
    Endpoint to upload and ingest a file.
    Supports PDF, DOCX, TXT.
    """
    try:
        # Initialize Ingestion Service
        from app.services.ingestion import IngestionManager
        from app.core.cache import CacheLayer
        
        cache = CacheLayer(settings.REDIS_URL)
        manager = IngestionManager(db)
        
        # Process file
        result = await manager.process_document(
            file_path=file.file,
            file_type=file.filename,
            tenant_id=tenant_id
        )
        
        return result
    except Exception as e:
        status.HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(e)}"
        )


# Include RAG Chat Router
app.include_router(chat.router)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=settings.DEBUG
    )
