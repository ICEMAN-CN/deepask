"""
Session and Memory Management
Handles multi-round conversations and context compression.
"""
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models.base import ChatSession
from app.core.cache import CacheLayer


class MemoryManager:
    """Manages chat history and summaries for multi-round conversations"""
    
    def __init__(self, db: Session, cache: CacheLayer):
        self.db = db
        self.cache = cache
        self.session_ttl = 86400  # 24 hours
    
    async def create_session(self, tenant_id: str, title: str = None) -> str:
        """
        Create a new chat session
        
        Returns:
            session_id
        """
        session_id = f"sess_{datetime.now().timestamp()}_{tenant_id}"
        
        # Create session record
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
    
    async def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        metadata: Optional[Dict] = None
    ):
        """
        Add a message to a session
        """
        # Fetch session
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
    
    async def get_session_messages(
        self,
        session_id: str,
        limit: int = 50
    ) -> List[Dict]:
        """
        Get chat history for a session
        
        Args:
            session_id: Session ID
            limit: Max number of recent messages to return
            
        Returns:
            List of message objects
        """
        session = self.db.query(ChatSession).filter(
            ChatSession.id == session_id
        ).first()
        
        if not session:
            return []
        
        messages = session.messages if session.messages else []
        
        # Return most recent messages
        return messages[-limit:] if len(messages) > limit else messages
    
    async def generate_summary(
        self,
        session_id: str
    ) -> str:
        """
        Generate conversation summary for context compression
        
        Returns:
            Summary string
        """
        session = self.db.query(ChatSession).filter(
            ChatSession.id == session_id
        ).first()
        
        if not session or not session.messages:
            return ""
        
        # This is a stub - actual implementation would call LLM
        # For now, return a simple summary
        message_count = len(session.messages)
        
        summary = f"This conversation contains {message_count} messages. " \
                   "Last message was at {session.updated_at}"
        
        return summary
    
    async def check_session_expiry(self, session_id: str) -> bool:
        """
        Check if a session has expired (based on TTL)
        
        Returns:
            True if expired
        """
        session = self.db.query(ChatSession).filter(
            ChatSession.id == session_id
        ).first()
        
        if not session:
            return True
        
        age = datetime.now() - session.updated_at
        return age > timedelta(seconds=self.session_ttl)
