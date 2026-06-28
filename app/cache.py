from typing import Dict, Any, Optional
import hashlib
import json
import time

class ResponseCache:
    """Simple in-memory cache for API responses."""
    
    def __init__(self, max_size: int = 100, ttl_seconds: int = 3600):
        self.cache = {}
        self.max_size = max_size
        self.ttl_seconds = ttl_seconds
    
    def _generate_key(self, query: str, company_filter: Optional[str], top_k: int) -> str:
        """Generate cache key from request parameters."""
        key_data = f"{query}|{company_filter}|{top_k}"
        return hashlib.md5(key_data.encode()).hexdigest()
    
    def get(self, query: str, company_filter: Optional[str], top_k: int) -> Optional[Dict[str, Any]]:
        """Get cached response if available and not expired."""
        key = self._generate_key(query, company_filter, top_k)
        
        if key in self.cache:
            entry = self.cache[key]
            if time.time() - entry['timestamp'] < self.ttl_seconds:
                return entry['response']
            else:
                # Expired, remove it
                del self.cache[key]
        
        return None
    
    def set(self, query: str, company_filter: Optional[str], top_k: int, response: Dict[str, Any]):
        """Cache a response."""
        key = self._generate_key(query, company_filter, top_k)
        
        # If cache is full, remove oldest entry
        if len(self.cache) >= self.max_size:
            oldest_key = min(self.cache.keys(), key=lambda k: self.cache[k]['timestamp'])
            del self.cache[oldest_key]
        
        self.cache[key] = {
            'response': response,
            'timestamp': time.time()
        }
    
    def clear(self):
        """Clear all cached entries."""
        self.cache.clear()
    
    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "ttl_seconds": self.ttl_seconds
        }

# Global cache instance
response_cache = ResponseCache(max_size=100, ttl_seconds=1800)  # 30 min TTL