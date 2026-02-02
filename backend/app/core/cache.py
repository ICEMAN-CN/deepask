"""
Redis Cache Layer
Implements Query and Embedding caching strategies.
"""
import json
import hashlib
from typing import Optional, List
from redis import Redis


class CacheLayer:
    """Manages Redis Caching"""
    
    def __init__(self, redis_url: str = "redis://localhost:6379/0"):
        self.client = Redis.from_url(redis_url, decode_responses=True)
    
    def _get_key(self, prefix: str, tenant_id: str, value: str) -> str:
        """Generate cache key"""
        # Include tenant_id for isolation
        return f"{prefix}:{tenant_id}:{value}"
    
    def get_query_cache(self, tenant_id: str, query: str) -> Optional[List[Document]]:
        """
        Get cached query results (L1 Cache)
        
        Args:
            tenant_id: Tenant ID
            query: User query string
            
        Returns:
            List of documents or None if not cached/expired
        """
        query_hash = hashlib.sha256(query.encode('utf-8')).hexdigest()
        key = self._get_key("query", tenant_id, query_hash)
        
        try:
            cached_data = self.client.get(key)
            if cached_data:
                return json.loads(cached_data)
            return None
        except Exception:
            return None
    
    def set_query_cache(self, tenant_id: str, query: str, documents: List[Document], ttl: int = 3600):
        """
        Set cached query results
        
        Args:
            tenant_id: Tenant ID
            query: User query string
            documents: List of document objects
            ttl: Time to live in seconds (default: 1 hour)
        """
        query_hash = hashlib.sha256(query.encode('utf-8')).hexdigest()
        key = self._get_key("query", tenant_id, query_hash)
        
        try:
            # Serialize documents to JSON
            # Note: We only cache IDs and basic metadata to save memory
            cache_data = json.dumps([{
                "id": doc.id,
                "title": doc.title,
                "metadata": doc.metadata
            } for doc in documents])
            
            self.client.setex(key, ttl, cache_data)
            return True
        except Exception as e:
            print(f"Cache write error: {str(e)}")
            return False
    
    def get_embedding_cache(self, content_hash: str, tenant_id: str) -> Optional[List[float]]:
        """
        Get cached embeddings (L2 Cache)
        
        Args:
            content_hash: SHA256 hash of document content
            tenant_id: Tenant ID
            
        Returns:
            List of embedding vectors or None
        """
        key = self._get_key("embedding", tenant_id, content_hash)
        
        try:
            cached_data = self.client.get(key)
            if cached_data:
                return json.loads(cached_data)
            return None
        except Exception:
            return None
    
    def set_embedding_cache(self, content_hash: str, tenant_id: str, embedding: List[float], ttl: int = 2592000):
        """
        Set cached embeddings
        
        Args:
            content_hash: SHA256 hash
            tenant_id: Tenant ID
            embedding: List of float vectors
            ttl: Time to live in seconds (default: 30 days)
        """
        key = self._get_key("embedding", tenant_id, content_hash)
        
        try:
            self.client.setex(key, ttl, json.dumps(embedding))
            return True
        except Exception as e:
            print(f"Cache write error: {str(e)}")
            return False
    
    def invalidate_tenant_cache(self, tenant_id: str, pattern: str = "*"):
        """
        Invalidate all cache entries for a specific tenant
        
        Args:
            tenant_id: Tenant ID
            pattern: Key pattern to delete (default: *)
        """
        try:
            # Redis pattern matching is expensive, but needed for invalidation
            scan_cursor = 0
            while True:
                keys = self.client.scan(match=f"{pattern}:{tenant_id}:*", count=100, cursor=scan_cursor)
                if keys[0] == 0:
                    break
                
                self.client.delete(*keys[1])
                scan_cursor = keys[1]
        except Exception as e:
            print(f"Cache invalidation error: {str(e)}")
            return False
