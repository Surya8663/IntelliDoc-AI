from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Working"}

@app.get("/health")
def health():
    return {"status": "ok"}

# Create inline routers
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

# Auth router
auth = APIRouter()

class User(BaseModel):
    email: str
    password: str
    name: str

@auth.post("/signup")
def signup(user: User):
    return {"user": "created", "id": 1}

@auth.post("/login")
def login(email: str, password: str):
    return {"token": "abc", "user_id": 1}

@auth.get("/me")
def me():
    return {"id": 1, "email": "test@test.com"}

# Documents router
docs = APIRouter()

@docs.post("/upload")
def upload(file: UploadFile = File(...)):
    return {"filename": file.filename}

@docs.get("/")
def list_docs():
    return {"docs": [{"id": 1, "name": "test.pdf"}]}

# Query router
query = APIRouter()

@query.post("/ask")
def ask(question: str):
    return {"answer": f"Answer to: {question}"}

@query.get("/history")
def history():
    return {"queries": []}

# Include all routers
app.include_router(auth, prefix="/auth", tags=["Auth"])
app.include_router(docs, prefix="/documents", tags=["Docs"])
app.include_router(query, prefix="/query", tags=["Query"])

if __name__ == "__main__":
    print("Server: http://localhost:8000")
    print("Docs: http://localhost:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)
