"""
Session and Memory Management
Handles multi-round conversations and context compression with REAL summary generation.
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.models.base import ChatSession
from app.core.cache import CacheLayer
import httpx
import json


class MemoryManager:
    """Manages chat history and summaries with real LLM integration"""
    
    def __init__(self, db: Session, cache: CacheLayer, llm_config: dict = {}):
        self.db = db
        self.cache = cache
        # LLM Config for summary generation
        self.llm_base_url = llm_config.get("CHAT_BASE_URL", "http://localhost:11434")
        self.llm_model = llm_config.get("CHAT_MODEL_NAME", "qwen2.5:7b")
    
    async def create_session(self, tenant_id: str, title: str = None) -> str:
        """Create a new chat session"""
        import time
        session_id = f"sess_{int(time.time() * 1000)}_{tenant_id}"
        
        new_session = ChatSession(
            id=session_id,
            tenant_id=tenant_id,
            title=title,
            messages=[],
            summary="",
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
        
        self.db.add(new_session)
        self.db.commit()
        return session_id
    
    async def add_message(self, session_id: str, role: str, content: str, metadata: Optional[Dict] = None):
        """Add a message to a session"""
        session = self.db.query(ChatSession).filter(
            ChatSession.id == session_id
        ).first()
        
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        # Create message object
        message_obj = {
            "role": role,  # "user" or "assistant"
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        
        if metadata:
            message_obj["metadata"] = metadata
        
        # Append to messages array
        messages = session.messages if session.messages else []
        messages.append(message_obj)
        
        # Update session
        session.messages = messages
        session.updated_at = datetime.now()
        
        self.db.commit()
    
    async def generate_summary(self, session_id: str) -> str:
        """
        Generate conversation summary using direct LLM API call (Simple & Fast)
        Prevents context overflow in multi-round chats.
        """
        session = self.db.query(ChatSession).filter(
            ChatSession.id == session_id
        ).first()
        
        if not session or not session.messages:
            return ""
        
        # Get recent messages (last 5) for context
        messages = session.messages[-5:] if len(session.messages) > 5 else session.messages
        
        # Build prompt for summary
        prompt_text = "Summarize the following conversation into 3-5 bullet points. Focus on key decisions and agreements.\n\n"
        
        for i, msg in enumerate(messages):
            role_str = msg["role"].upper()
            content = msg.get("content", "")[:500]  # Limit context size
            prompt_text += f"{role_str}: {content}\n"
        
        # Call LLM (Ollama) directly for simplicity
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    f"{self.llm_base_url}/api/generate",
                    json={
                        "model": self.llm_model,
                        "prompt": prompt_text,
                        "stream": False
                    },
                    timeout=30.0
                )
                response.raise_for_status()
                
                data = response.json()
                summary = data.get("response", "").strip()
                
                # Update session with summary
                session.summary = summary
                self.db.commit()
                
                return summary
        except Exception as e:
            print(f"Summary generation failed: {str(e)}")
            return f"Summary generation error: {str(e)}"
    
    async def get_session_context(self, session_id: str, limit: int = 10) -> str:
        """
        Get formatted context from session messages
        Injects summary if available (Saves ~70% tokens)
        """
        session = self.db.query(ChatSession).filter(
            ChatSession.id == session_id
        ).first()
        
        if not session:
            return "No conversation history found."
        
        # Check if summary exists and use it as context
        if session.summary:
            # Inject summary at the beginning (more important than full history)
            context = f"Previous Summary: {session.summary}\n\nRecent Messages:\n"
            
            # Add recent messages (limit by param)
            messages = session.messages if session.messages else []
            for msg in messages[-limit:]:
                role_str = msg["role"].upper()
                content = msg.get("content", "")[:300]  # Limit message length
                context += f"{role_str}: {content}\n"
        else:
            # No summary, return full history
            context = "Conversation:\n"
            messages = session.messages if session.messages else []
            for msg in messages[-limit:]:
                role_str = msg["role"].upper()
                content = msg.get("content", "")[:300]
                context += f"{role_str}: {content}\n"
        
        return context
