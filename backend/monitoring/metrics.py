# backend/monitoring/metrics.py

from prometheus_client import Counter, Histogram, Gauge, generate_latest
from fastapi import Response
import time
from typing import Callable

# Metrics definitions
REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)

REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["method", "endpoint"]
)

ACTIVE_USERS = Gauge(
    "active_users",
    "Number of active users"
)

LLM_CALLS = Counter(
    "llm_calls_total",
    "Total LLM API calls",
    ["provider", "model", "status"]
)

DOCUMENT_PROCESSING_TIME = Histogram(
    "document_processing_seconds",
    "Document processing time"
)

class MetricsMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            method = scope["method"]
            path = scope["path"]
            start_time = time.time()

            async def send_wrapper(message):
                if message["type"] == "http.response.start":
                    status = message["status"]
                    REQUEST_COUNT.labels(
                        method=method,
                        endpoint=path,
                        status=status
                    ).inc()

                    REQUEST_LATENCY.labels(
                        method=method,
                        endpoint=path
                    ).observe(time.time() - start_time)

                await send(message)

            await self.app(scope, receive, send_wrapper)
        else:
            await self.app(scope, receive, send)

def track_llm_call(provider: str, model: str):
    def decorator(func: Callable):
        async def wrapper(*args, **kwargs):
            try:
                result = await func(*args, **kwargs)
                LLM_CALLS.labels(
                    provider=provider,
                    model=model,
                    status="success"
                ).inc()
                return result
            except Exception:
                LLM_CALLS.labels(
                    provider=provider,
                    model=model,
                    status="error"
                ).inc()
                raise
        return wrapper
    return decorator

def metrics_response():
    return Response(
        content=generate_latest(),
        media_type="text/plain"
    )
