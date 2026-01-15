from fastapi import FastAPI, APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import os

# Create main app
app = FastAPI(title="IntelliDoc AI", version="1.0.0")

# Create routers
auth_router = APIRouter(prefix="/auth", tags=["Authentication"])
docs_router = APIRouter(prefix="/documents", tags=["Documents"])
query_router = APIRouter(prefix="/query", tags=["Query"])

# ===== AUTH ENDPOINTS =====
class UserCreate(BaseModel):
    email: str
    password: str
    full_name: str

@auth_router.post("/signup")
async def signup(user: UserCreate):
    return {
        "message": "User created (mock)",
        "user_id": 1,
        "email": user.email
    }

@auth_router.post("/login")
async def login(email: str, password: str):
    return {
        "message": "Login successful",
        "token": "mock_token_123",
        "user_id": 1
    }

@auth_router.get("/me")
async def get_me():
    return {
        "id": 1,
        "email": "test@example.com",
        "full_name": "Test User"
    }

# ===== DOCUMENT ENDPOINTS =====
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@docs_router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    content = await file.read()
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    with open(file_path, "wb") as f:
        f.write(content)
    
    return {
        "message": "File uploaded",
        "filename": file.filename,
        "size": len(content)
    }

@docs_router.get("/")
async def list_documents():
    return {
        "documents": [
            {"id": 1, "filename": "test.pdf", "size": 1024},
            {"id": 2, "filename": "report.docx", "size": 2048}
        ]
    }

# ===== QUERY ENDPOINTS =====
class QuestionRequest(BaseModel):
    question: str
    document_ids: Optional[List[int]] = None

@query_router.post("/ask")
async def ask_question(request: QuestionRequest):
    answer = f"Mock answer to: {request.question}"
    return {
        "answer": answer,
        "query_id": 1,
        "confidence": 0.9
    }

@query_router.get("/history")
async def query_history():
    return {
        "queries": [
            {"id": 1, "question": "What is this?", "answer": "Mock answer"}
        ]
    }

# ===== INCLUDE ROUTERS =====
app.include_router(auth_router)
app.include_router(docs_router)
app.include_router(query_router)

# ===== BASIC ENDPOINTS =====
@app.get("/")
async def root():
    return {
        "message": "IntelliDoc AI API is running!",
        "endpoints": [
            "/auth/signup",
            "/auth/login",
            "/auth/me",
            "/documents/upload",
            "/documents/",
            "/query/ask",
            "/query/history"
        ]
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.get("/test")
async def test():
    return {"test": "working", "all_endpoints": "available"}

if __name__ == "__main__":
    import uvicorn
    print("Starting IntelliDoc AI API...")
    print("Open: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
