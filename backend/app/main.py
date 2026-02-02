"""
DeepAsk Backend Entry Point
FastAPI application with health check and RAG endpoints.
"""
from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.database import engine, Base, get_db
from sqlalchemy.orm import Session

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
async def ingest_file(file: UploadFile, tenant_id: str, source_type: str, db: Session = Depends(get_db)):
    """
    Endpoint to upload and ingest a file.
    Supports PDF, DOCX, TXT.
    """
    # Implementation in Phase 2
    pass


@app.post("/api/v1/chat")
async def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    """
    Core RAG Chat Endpoint.
    Accepts query, tenant context, and returns answer with citations.
    """
    # Implementation in Phase 3
    pass


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8001,
        reload=settings.DEBUG
    )
