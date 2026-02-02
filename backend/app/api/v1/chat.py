"""
Chat Endpoint
Core RAG Chat API with Streaming support.
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel, Field
from typing import List, Optional, AsyncGenerator
from sqlalchemy.orm import Session
from app.models.base import ChatSession
from app.core.retriever import Retriever
from app.core.prompt import PromptService
from app.core.memory import MemoryManager
from app.core.embedding import EmbeddingService
from app.database import get_db


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    query: str = Field(..., description="User's question or query")
    tenant_id: str = Field(..., description="Tenant ID for multi-tenancy")
    session_id: Optional[str] = Field(None, description="Existing session ID to continue")
    source_type: Optional[str] = Field(None, description="Business type (book, legal, inventory)")
    stream: bool = Field(True, description="Enable streaming response")


class ChatMessage(BaseModel):
    """Model for chat messages"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: Optional[str] = None


router = APIRouter()
prompt_service = PromptService()


@router.post("/api/v1/chat")
async def chat(
    request: ChatRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Core RAG Chat Endpoint
    
    Supports:
    - Hybrid Search (Vector + Keyword)
    - Reranking
    - Multi-round Conversation Memory
    - Streaming Response
    - Citation (Source Document IDs)
    """
    
    # Initialize services
    retriever = Retriever(db)
    memory_manager = MemoryManager(db)
    
    # 1. Handle Session Management
    if not request.session_id:
        session_id = await memory_manager.create_session(request.tenant_id)
    else:
        session_id = request.session_id
    
    # 2. Retrieve Conversation Context (Optional: Memory Management)
    # We can skip this for MVP and rely on Retriever's context
    # history = await memory_manager.get_session_messages(session_id, limit=5)
    
    # 3. RAG Retrieval
    retrieved_docs = await retriever.hybrid_search(
        query=request.query,
        tenant_id=request.tenant_id,
        top_k=5
    )
    
    if not retrieved_docs:
        raise HTTPException(status_code=404, detail="No relevant documents found")
    
    # 4. Build Prompt
    # Select template based on source_type
    template_name = request.source_type if request.source_type else "default"
    formatted_context = prompt_service.format_context(
        [{"id": doc["id"], "title": doc["title"], "content": doc["content"]} for doc in retrieved_docs]
    )
    
    system_prompt = prompt_service.build_prompt(
        template_name=template_name,
        context=formatted_context,
        query=request.query
    )
    
    # 5. Save User Message to Session
    await memory_manager.add_message(
        session_id=session_id,
        role="user",
        content=request.query
    )
    
    # 6. Generate Response (Stub - actual LLM call in Phase 3)
    # For now, we'll return a simple response
    # Real implementation would call LLM here with streaming support
    
    assistant_message_content = f"Based on the retrieved {len(retrieved_docs)} documents, here is the answer..."
    
    # Add citations
    citations = [doc["id"] for doc in retrieved_docs]
    
    response_text = f"{assistant_message_content}\n\nSources: {citations}"
    
    # 7. Save Assistant Message to Session
    await memory_manager.add_message(
        session_id=session_id,
        role="assistant",
        content=response_text,
        metadata={"citations": citations}
    )
    
    # Return response (Stubbed for now - will be LLM in Phase 3)
    return {
        "session_id": session_id,
        "answer": response_text,
        "citations": citations,
        "retrieved_docs_count": len(retrieved_docs)
    }
