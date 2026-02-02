"""
RAG Retriever Service
Implements Hybrid Search (Vector + Keyword) and Reranking.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.models.base import Document
from app.core.embedding import EmbeddingService
from app.core.cache import CacheLayer


class Retriever:
    """Core Retrieval Logic with Hybrid Search and Reranking"""
    
    def __init__(self, db: Session, cache: CacheLayer, embedding_service: EmbeddingService):
        self.db = db
        self.cache = cache
        self.embedding_service = embedding_service
        self.dim = 1536  # Default dimension, should be dynamic
    
    async def hybrid_search(self, query: str, tenant_id: str, top_k: int = 5) -> List[Document]:
        """
        Execute Hybrid Search: Vector + Keyword + Reranking
        
        Args:
            query: User query string
            tenant_id: Tenant ID for isolation
            top_k: Number of results to return
            
        Returns:
            List of relevant documents
        """
        # 1. Check Query Cache (L1)
        cached_docs = await self.cache.get_query_cache(tenant_id, query)
        if cached_docs:
            return cached_docs
        
        # 2. Embed Query
        query_vector = await self.embedding_service.embed_query(query)
        if not query_vector:
            # Fallback to Keyword Search if embedding fails
            return await self._keyword_search(query, tenant_id, top_k)
        
        # 3. Vector Search (pgvector)
        vector_results = await self._vector_search(query_vector, tenant_id, top_k)
        
        # 4. Keyword Search (Postgres tsquery)
        keyword_results = await self._keyword_search(query, tenant_id, top_k)
        
        # 5. Reciprocal Rank Fusion (RRF) - Simple Score
        combined_results = self._rrf_fusion(vector_results, keyword_results, k=60)
        
        # 6. Rerank using LLM (Optional/Advanced)
        # reranked_results = await self._rerank(query, combined_results, tenant_id)
        
        # 7. Return Top-K
        return combined_results[:top_k]
    
    async def _vector_search(self, query_vector: List[float], tenant_id: str, top_k: int) -> List[Document]:
        """
        Execute pgvector cosine similarity search
        """
        # Convert vector to pgvector format string
        vector_str = "[" + ",".join(map(str, query_vector)) + "]"
        
        sql = text("""
            SELECT id, title, content, metadata,
                   1 - (embedding <=> :vector::vector) as similarity
            FROM documents
            WHERE tenant_id = :tenant_id
            ORDER BY embedding <=> :vector::vector
            LIMIT :limit
        """)
        
        result = await self.db.execute(
            sql,
            {"tenant_id": tenant_id, "vector": vector_str, "limit": top_k * 2}  # *2 for safety
        )
        
        rows = result.fetchall()
        return [{"id": r[0], "title": r[1], "content": r[2], "metadata": r[3]} for r in rows]
    
    async def _keyword_search(self, query: str, tenant_id: str, top_k: int) -> List[Document]:
        """
        Execute Postgres full-text search (tsquery)
        """
        # Simple tsquery (PostgreSQL search syntax)
        ts_query = f"plainto_tsquery('{query}')"
        
        sql = text("""
            SELECT id, title, content, metadata
            FROM documents
            WHERE tenant_id = :tenant_id
            AND to_tsvector('english', content) @@ :tsquery
            ORDER BY ts_rank(to_tsvector('english', content), :tsquery) DESC
            LIMIT :limit
        """)
        
        result = await self.db.execute(
            sql,
            {"tenant_id": tenant_id, "tsquery": ts_query, "limit": top_k}
        )
        
        rows = result.fetchall()
        return [{"id": r[0], "title": r[1], "content": r[2], "metadata": r[3]} for r in rows]
    
    def _rrf_fusion(self, vector_results: List, keyword_results: List, k: int = 60) -> List:
        """
        Reciprocal Rank Fusion (RRF)
        Combines results from multiple sources
        
        Score = 1 / (k + rank_from_source)
        """
        scores = {}
        
        # Score vector results (rank starts from 1)
        for i, doc in enumerate(vector_results):
            rank = i + 1
            scores[doc["id"]] = 1 / (k + rank)
        
        # Score keyword results (rank starts from 1)
        for i, doc in enumerate(keyword_results):
            rank = i + 1
            # Different document ID to avoid collisions if same doc appears in both
            doc_id = f"kw_{doc["id"]}"
            scores[doc_id] = 1 / (k + rank)
        
        # Sort by score
        sorted_docs = sorted(
            vector_results + keyword_results,
            key=lambda x: scores.get(x.get("id") or f"kw_{x['id']}"),
            reverse=True
        )
        
        return sorted_docs
