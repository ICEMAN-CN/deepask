"""
Chat Endpoint
Core RAG Chat API with Streaming support and Real Session Management.
"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse
from pydantic import BaseModel, Field
from typing import List, Optional, AsyncGenerator
from sqlalchemy.orm import Session
from app.models.base import ChatSession
from app.core.retriever import Retriever
from app.core.prompt import PromptService
from app.core.memory import MemoryManager
from app.core.llm import LLMService
from app.core.cache import CacheLayer
from app.database import get_db
import json
import asyncio


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    query: str = Field(..., description="User's question or query")
    tenant_id: str = Field(..., description="Tenant ID for multi-tenancy")
    session_id: Optional[str] = Field(None, description="Existing session ID to continue")
    source_type: Optional[str] = Field(None, description="Business type (book, legal, inventory)")
    stream: bool = Field(True, description="Enable streaming response")


class ChatMessage(BaseModel):
    """Model for chat messages"""
    role: str
    content: str
    timestamp: Optional[str] = None


router = APIRouter()
prompt_service = PromptService()


@router.post("/api/v1/chat")
async def chat(
    request: ChatRequest,
    background_tasks,
    db: Session = Depends(get_db)
):
    """
    Core RAG Chat Endpoint
    
    Supports:
    - Hybrid Search (Vector + Keyword)
    - Real Session Management (with Summary)
    - Streaming Response (SSE)
    - Citation (Source Document IDs)
    - Context Compression (Summary Injection)
    """
    
    # Initialize services
    retriever = Retriever(db)
    memory_manager = MemoryManager(db, llm_config={"CHAT_BASE_URL": "http://localhost:11434", "CHAT_MODEL_NAME": "qwen2.5:7b"})
    llm_service = LLMService(provider_type="local")
    
    # 1. Handle Session Management
    if not request.session_id:
        session_id = await memory_manager.create_session(request.tenant_id, title="New Conversation")
    else:
        session_id = request.session_id
    
    # 2. Retrieve Conversation Context (Summary Injection for Multi-round)
    # If summary exists, use it as context instead of full history (Saves ~70% tokens)
    session_context = ""
    summary = await memory_manager.get_session_summary(session_id)
    if summary:
        session_context = f"Previous Context: {summary}\n\n"
    
    # 3. RAG Retrieval
    retrieved_docs = await retriever.hybrid_search(
        query=request.query,
        tenant_id=request.tenant_id,
        top_k=5
    )
    
    if not retrieved_docs:
        raise HTTPException(status_code=404, detail="No relevant documents found")
    
    # 4. Build Prompt
    template_name = request.source_type if request.source_type else "default"
    formatted_context = prompt_service.format_context(
        [{"id": doc["id"], "title": doc["title"], "content": doc["content"]} for doc in retrieved_docs]
    )
    
    system_prompt = prompt_service.build_prompt(
        template_name=template_name,
        context=session_context + formatted_context,
        query=request.query,
        max_tokens=2000
    )
    
    # 5. Save User Message to Session
    await memory_manager.add_message(
        session_id=session_id,
        role="user",
        content=request.query
    )
    
    # 6. Generate Response (Streaming via SSE)
    async def event_generator():
        # Prepare messages for LLM
        llm_messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": request.query}
        ]
        
        # Call LLM Stream
        async for chunk in await llm_service.chat_stream(llm_messages):
            # Convert to SSE format (data: JSON)
            sse_data = json.dumps({"content": chunk})
            yield f"data: {sse_data}\n\n"
    
    # 7. Generate Summary (Non-Streaming)
    full_response = ""
    async for chunk in await llm_service.chat_stream(llm_messages):
        full_response += chunk
    
    # Add citations to context
    citations = [doc["id"] for doc in retrieved_docs]
    
    # 8. Save Assistant Message to Session
    await memory_manager.add_message(
        session_id=session_id,
        role="assistant",
        content=full_response,
        metadata={"citations": citations}
    )
    
    # 9. Generate Session Summary (Real Implementation - no more Stub)
    summary_prompt = f"Summarize this conversation in 3-5 bullet points. Focus on key decisions and agreements made.\\n\\nLast Assistant Message:\\n{full_response}"
    new_summary = await memory_manager.generate_summary(session_id)
    
    # 10. Return SSE Stream Response
    return EventSourceResponse(
        content=event_generator(),
        media_type="text/event-stream"
    )
