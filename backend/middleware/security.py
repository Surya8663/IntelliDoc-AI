# backend/middleware/security.py
from fastapi import Request, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
import time
from typing import Dict, List
import redis

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.redis_client = redis.Redis(host='localhost', port=6379, db=0)
        self.requests_per_minute = requests_per_minute
    
    async def dispatch(self, request: Request, call_next):
        # Get client IP
        client_ip = request.client.host
        path = request.url.path
        
        # Skip rate limiting for certain paths
        if path.startswith("/docs") or path.startswith("/redoc"):
            return await call_next(request)
        
        # Create rate limit key
        minute = int(time.time() / 60)
        key = f"rate_limit:{client_ip}:{minute}"
        
        # Increment and check
        current = self.redis_client.incr(key)
        if current == 1:
            self.redis_client.expire(key, 60)  # Expire after 1 minute
        
        if current > self.requests_per_minute:
            raise HTTPException(
                status_code=429,
                detail="Rate limit exceeded. Please try again later."
            )
        
        response = await call_next(request)
        return response

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        
        # Add security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        response.headers["Content-Security-Policy"] = "default-src 'self'"
        
        return response

class AuditMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        # Log request start
        start_time = time.time()
        
        # Process request
        response = await call_next(request)
        
        # Calculate processing time
        process_time = time.time() - start_time
        
        # Log audit information
        audit_log = {
            "timestamp": time.time(),
            "client_ip": request.client.host,
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "process_time": process_time,
            "user_agent": request.headers.get("user-agent", ""),
            "content_length": response.headers.get("content-length", 0)
        }
        
        # In production, save to database or logging service
        print(f"AUDIT: {audit_log}")
        
        return response