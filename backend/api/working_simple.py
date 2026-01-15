from fastapi import FastAPI, APIRouter
import uvicorn

# Create app
app = FastAPI(title="IntelliDoc AI", version="1.0.0")

# Create inline routers (no imports needed)
auth_router = APIRouter()
docs_router = APIRouter()
query_router = APIRouter()

# ===== AUTH ENDPOINTS =====
@auth_router.post("/signup")
def signup():
    return {"message": "Signup endpoint"}

@auth_router.post("/login")
def login():
    return {"message": "Login endpoint"}

@auth_router.get("/me")
def me():
    return {"user": "test"}

@auth_router.get("/users")
def users():
    return {"users": []}

# ===== DOCUMENT ENDPOINTS =====
@docs_router.post("/upload")
def upload():
    return {"message": "Upload endpoint"}

@docs_router.get("/")
def list_docs():
    return {"documents": []}

@docs_router.get("/{doc_id}")
def get_doc(doc_id: int):
    return {"id": doc_id, "filename": "test.pdf"}

@docs_router.delete("/{doc_id}")
def delete_doc(doc_id: int):
    return {"message": f"Deleted {doc_id}"}

# ===== QUERY ENDPOINTS =====
@query_router.post("/ask")
def ask(question: str):
    return {"answer": f"Answer to: {question}"}

@query_router.get("/history")
def history():
    return {"queries": []}

@query_router.get("/{query_id}")
def get_query(query_id: int):
    return {"id": query_id, "question": "test"}

@query_router.post("/{query_id}/feedback")
def feedback(query_id: int, feedback: int):
    return {"message": f"Feedback for {query_id}: {feedback}"}

# ===== INCLUDE ALL ROUTERS =====
app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(docs_router, prefix="/documents", tags=["Documents"])
app.include_router(query_router, prefix="/query", tags=["Query"])

# ===== BASIC ENDPOINTS =====
@app.get("/")
def root():
    return {"message": "IntelliDoc AI API", "endpoints": 14}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.get("/debug")
def debug():
    routes = []
    for route in app.routes:
        if hasattr(route, "methods"):
            routes.append({
                "path": route.path,
                "methods": list(route.methods)
            })
    return {"total": len(routes), "routes": routes}

if __name__ == "__main__":
    print("íº€ Starting IntelliDoc AI")
    print("í³š Docs: http://localhost:8000/docs")
    print(f"âœ… Total endpoints: 14")
    uvicorn.run(app, host="0.0.0.0", port=8000)
