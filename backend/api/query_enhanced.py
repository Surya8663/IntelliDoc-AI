# backend/api/query_enhanced.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional

from models.database import get_db, User
from core.retrieval.multi_document import MultiDocumentRetriever
from core.generation.llm_integration import LLMClient
from utils.auth import get_current_user

router = APIRouter(prefix="/enhanced")

class EnhancedQueryRequest(BaseModel):
    question: str
    document_ids: Optional[List[int]] = None
    analyze_contradictions: bool = False
    compare_documents: bool = False

@router.post("/ask")
async def enhanced_ask(
    request: EnhancedQueryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Enhanced query with multi-document support"""
    
    retriever = MultiDocumentRetriever()
    llm_client = LLMClient()
    
    # Retrieve across documents
    retrieved_chunks = retriever.retrieve_across_documents(
        request.question,
        request.document_ids,
        k=8
    )
    
    # Generate answer
    response = await llm_client.generate_answer(request.question, retrieved_chunks)
    
    # Add document analysis if requested
    if request.analyze_contradictions:
        contradictions = retriever.find_contradictions(retrieved_chunks)
        response["contradictions"] = contradictions
    
    if request.compare_documents and len(set(c["document_id"] for c in retrieved_chunks)) > 1:
        response["document_comparison"] = {
            "documents_used": len(set(c["document_id"] for c in retrieved_chunks)),
            "message": "Information synthesized from multiple documents"
        }
    
    return response