from fastapi import FastAPI
import uvicorn

app = FastAPI(title="IntelliDoc AI", version="1.0.0")

# Basic endpoints
@app.get("/")
def root():
    return {"message": "API is running"}

@app.get("/health")
def health():
    return {"status": "healthy"}

# Include routers if they exist
try:
    from api.auth import router as auth_router
    app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
    print("Auth router loaded")
except:
    print("Auth router not available")

try:
    from api.documents import router as docs_router
    app.include_router(docs_router, prefix="/documents", tags=["Documents"])
    print("Documents router loaded")
except:
    print("Documents router not available")

try:
    from api.query import router as query_router
    app.include_router(query_router, prefix="/query", tags=["Query"])
    print("Query router loaded")
except:
    print("Query router not available")

@app.get("/test")
def test():
    return {"all_routers": "loaded"}

if __name__ == "__main__":
    print("Starting server on http://localhost:8000")
    print("Open: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
