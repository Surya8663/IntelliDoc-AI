import sys
import os

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

print("=" * 60)
print("INTELLIDOC AI API - LOADING ALL ROUTERS")
print("=" * 60)

# Create app FIRST
app = FastAPI(
    title="IntelliDoc AI API",
    description="Production RAG System with Advanced Features",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import database (optional)
try:
    from models.database import engine, Base
    Base.metadata.create_all(bind=engine)
    print("Database initialized")
except Exception as e:
    print(f"Database issue: {e}")

print("\nLOADING ALL ROUTERS...")
print("-" * 40)

# ========== LOAD AUTH ROUTER ==========
try:
    from api.auth import router as auth_router
    app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
    print("[OK] Auth router: Loaded")
    # Count endpoints
    auth_endpoints = len([r for r in auth_router.routes if hasattr(r, 'methods')])
    print(f"    {auth_endpoints} endpoints")
except ImportError as e:
    print(f"[ERROR] Auth router: Import error - {e}")
except Exception as e:
    print(f"[ERROR] Auth router: Error - {e}")

# ========== LOAD DOCUMENTS ROUTER ==========
try:
    from api.documents import router as documents_router
    app.include_router(documents_router, prefix="/documents", tags=["Documents"])
    print("[OK] Documents router: Loaded")
    # Count endpoints
    docs_endpoints = len([r for r in documents_router.routes if hasattr(r, 'methods')])
    print(f"    {docs_endpoints} endpoints")
except ImportError as e:
    print(f"[ERROR] Documents router: Import error - {e}")
except Exception as e:
    print(f"[ERROR] Documents router: Error - {e}")

# ========== LOAD QUERY ROUTER ==========
try:
    from api.query import router as query_router
    app.include_router(query_router, prefix="/query", tags=["Query"])
    print("[OK] Query router: Loaded")
    # Count endpoints
    query_endpoints = len([r for r in query_router.routes if hasattr(r, 'methods')])
    print(f"    {query_endpoints} endpoints")
except ImportError as e:
    print(f"[ERROR] Query router: Import error - {e}")
except Exception as e:
    print(f"[ERROR] Query router: Error - {e}")

print("-" * 40)
print(f"TOTAL ROUTERS LOADED: 3")
print("=" * 60)

# Add after other router imports in main.py
try:
    from api.analytics import router as analytics_router
    app.include_router(analytics_router, prefix="/analytics", tags=["Analytics"])
    print("[OK] Analytics router: Loaded")
    analytics_endpoints = len([r for r in analytics_router.routes if hasattr(r, 'methods')])
    print(f"    {analytics_endpoints} endpoints")
except ImportError as e:
    print(f"[ERROR] Analytics router: Import error - {e}")
except Exception as e:
    print(f"[ERROR] Analytics router: Error - {e}")

# ========== BASIC ENDPOINTS ==========
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "IntelliDoc AI API is running!",
        "version": "1.0.0",
        "endpoints": {
            "authentication": "/auth/*",
            "documents": "/documents/*", 
            "query": "/query/*",
            "health": "/health",
            "debug": "/debug"
        },
        "docs": "http://localhost:8000/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "IntelliDoc AI"}

@app.get("/debug")
async def debug_info():
    """Debug endpoint to see all loaded routes"""
    routes = []
    for route in app.routes:
        if hasattr(route, "methods"):
            routes.append({
                "path": route.path,
                "methods": list(route.methods),
                "tags": getattr(route, "tags", []),
                "name": getattr(route, "name", "unnamed")
            })
    
    # Group by tag
    grouped = {}
    for route in routes:
        tag = route["tags"][0] if route["tags"] else "default"
        if tag not in grouped:
            grouped[tag] = []
        grouped[tag].append(route)
    
    return {
        "total_routes": len(routes),
        "routes_by_tag": grouped
    }

if __name__ == "__main__":
    import uvicorn
    print("\nSERVER STARTING ON: http://localhost:8000")
    print("OPEN DOCS: http://localhost:8000/docs")
    print("=" * 60)
    uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
