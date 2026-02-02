"""
Ingestion Service
Core logic for data ingestion: deduplication, chunking, embedding, and DB writing.
"""
from typing import List, Optional, Tuple
from sqlalchemy.orm import Session
from app.models.base import Document
from app.adapters.local_adapter import LocalAdapter
from app.core.cache import CacheLayer
from app.config import settings
from hashlib import sha256
import asyncio


class IngestionManager:
    """Manages the ingestion pipeline"""
    
    def __init__(self, db: Session):
        self.db = db
        self.local_adapter = LocalAdapter(db)
        self.cache = CacheLayer(settings.REDIS_URL)
        
        # Configuration
        self.chunk_size = settings.RAG_CHUNK_SIZE
        self.batch_size = 32  # Optimize for embeddings
        
    async def process_document(self, file_path: str, file_type: str, tenant_id: str) -> Tuple[bool, str]:
        """
        Main entry point for processing a single document
        
        Returns:
            (success, document_id)
        """
        try:
            # 1. Parse the file
            documents = await self.local_adapter.process_file(file_path, file_type, tenant_id)
            
            if not documents:
                return False, "Parsing failed"
            
            doc = documents[0]
            
            # 2. Check for duplication using content_hash
            existing_doc = self.db.query(Document).filter(
                Document.content_hash == doc.content_hash,
                Document.tenant_id == tenant_id
            ).first()
            
            if existing_doc:
                # Document already exists, check if we should update
                if settings.FORCE_UPDATE:
                    # Update existing document (delete old, insert new)
                    self.db.delete(existing_doc)
                    self.db.commit()
                else:
                    return False, "Document already exists (use force_update=True)"
            
            # 3. Chunk the content (Simple fixed-size strategy)
            chunks = self._chunk_text(doc.content)
            
            # 4. Generate embeddings (Phase 3 stub - calls service)
            # embeddings = await self.embedding_service.embed_batch(chunks)
            # For now, we store null and batch update later
            # Or we can implement a simple mock embedding generator:
            embeddings = [[0.0] * 1536 for _ in chunks]
            
            # 5. Insert into database with embeddings
            # We'll store each chunk as a separate document for RAG retrieval
            chunk_docs = []
            for i, (chunk_text, embedding) in enumerate(zip(chunks, embeddings)):
                chunk_doc = Document(
                    id=f"{doc.id}_chunk_{i}",
                    tenant_id=tenant_id,
                    title=f"{doc.title} (Chunk {i+1})",
                    content=chunk_text,
                    metadata=doc.metadata,  # Preserve original metadata
                    embedding=embedding,  # Convert to string for pgvector
                    source_type=doc.source_type,
                    content_hash=sha256(chunk_text.encode('utf-8')).hexdigest()
                )
                chunk_docs.append(chunk_doc)
            
            # Batch insert
            try:
                self.db.add_all(chunk_docs)
                self.db.commit()
                
                # Clear embedding cache for this content_hash
                self.cache.invalidate_tenant_cache(tenant_id, "embedding")
                
                return True, doc.id
                
            except Exception as e:
                self.db.rollback()
                return False, f"Database error: {str(e)}"
                
        except Exception as e:
            return False, f"Processing error: {str(e)}"
    
    def _chunk_text(self, text: str) -> List[str]:
        """
        Simple fixed-size chunking strategy
        
        Args:
            text: Document content
            
        Returns:
            List of text chunks
        """
        if not text:
            return []
            
        chunks = []
        text_length = len(text)
        chunk_size = self.chunk_size
        overlap = settings.RAG_CHUNK_OVERLAP
        
        start = 0
        while start < text_length:
            end = min(start + chunk_size, text_length)
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - overlap
            
        return chunks
    
    async def batch_ingest(self, files: List[Tuple[str, str]], tenant_id: str) -> dict:
        """
        Ingest multiple files
        
        Returns:
            Summary statistics
        """
        results = {
            "total": len(files),
            "success": 0,
            "failed": 0,
            "errors": []
        }
        
        for file_path, file_type in files:
            success, msg = await self.process_document(file_path, file_type, tenant_id)
            
            if success:
                results["success"] += 1
            else:
                results["failed"] += 1
                results["errors"].append({
                    "file": file_path,
                    "reason": msg
                })
        
        return results
