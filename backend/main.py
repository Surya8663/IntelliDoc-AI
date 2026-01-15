# backend/main.py

from fastapi import FastAPI
from backend.monitoring.metrics import MetricsMiddleware, metrics_response

app = FastAPI()

# Add Prometheus middleware
app.add_middleware(MetricsMiddleware)

# Expose metrics endpoint
app.get("/metrics")(metrics_response)
