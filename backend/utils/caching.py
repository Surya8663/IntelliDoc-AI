# backend/utils/caching.py
import redis
import pickle
import hashlib
import json
from functools import wraps
from typing import Any, Callable

class CacheManager:
    def __init__(self):
        self.redis_client = redis.Redis(host='localhost', port=6379, db=1)
    
    def generate_key(self, func_name: str, *args, **kwargs) -> str:
        """Generate cache key from function name and arguments"""
        key_data = {
            "func": func_name,
            "args": args,
            "kwargs": kwargs
        }
        key_string = json.dumps(key_data, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def cache_result(self, ttl: int = 300):
        """Decorator to cache function results"""
        def decorator(func: Callable):
            @wraps(func)
            def wrapper(*args, **kwargs):
                # Generate cache key
                cache_key = self.generate_key(func.__name__, *args, **kwargs)
                
                # Try to get from cache
                cached = self.redis_client.get(cache_key)
                if cached:
                    return pickle.loads(cached)
                
                # Execute function
                result = func(*args, **kwargs)
                
                # Store in cache
                self.redis_client.setex(
                    cache_key,
                    ttl,
                    pickle.dumps(result)
                )
                
                return result
            return wrapper
        return decorator
    
    def invalidate_pattern(self, pattern: str):
        """Invalidate all cache keys matching pattern"""
        keys = self.redis_client.keys(pattern)
        if keys:
            self.redis_client.delete(*keys)

# Usage example
cache_manager = CacheManager()

@cache_manager.cache_result(ttl=600)  # Cache for 10 minutes
def get_document_embeddings(document_id: int):
    """This function's results will be cached"""
    # Your expensive computation here
    pass