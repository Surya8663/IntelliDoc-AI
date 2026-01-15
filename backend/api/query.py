from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
from loguru import logger

# Project-specific imports
from core.retrieval.retriever import HybridRetriever
from core.generation.llm_integration import LLMClient
from models.database import Document  # Assuming you might want to fetch doc names

router = APIRouter()

class QuestionRequest(BaseModel):
    question: str
    document_ids: Optional[List[int]] = None

# Initialize clients once when the server starts
# This is more efficient than creating them for each request
retriever = HybridRetriever()
llm_client = LLMClient()

@router.post("/")
async def query(request: QuestionRequest):
    """
    Handles a user query by performing a full RAG pipeline:
    1. Retrieve relevant document chunks.
    2. Generate an answer using an LLM with the retrieved context.
    3. Format and return the response.
    """
    if not request.question:
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    logger.info(f"Received query: '{request.question}'")

    try:
        # 1. Retrieve relevant document chunks
        logger.info("Step 1: Retrieving document chunks...")
        retrieved_chunks = retriever.hybrid_search(query=request.question, k=5)
        
        if not retrieved_chunks:
            logger.warning("No relevant document chunks found.")
            return {"answers": [{
                "source": "System",
                "page": 0,
                "content": "I couldn't find any relevant information in the uploaded documents to answer your question. Please try rephrasing or upload more documents.",
                "score": 0.0
            }]}

        logger.info(f"Retrieved {len(retrieved_chunks)} chunks.")

        # 2. Generate an answer using the LLM
        logger.info("Step 2: Generating answer with LLM...")
        llm_response = await llm_client.generate_answer(
            question=request.question,
            retrieved_chunks=retrieved_chunks
        )

        logger.info(f"LLM generated answer. Total sources used: {llm_response['sources_used']}")

        # 3. Format the response for the frontend
        # The frontend expects a list of "answers". We can use the main answer
        # and the citations for this.
        
        # Main answer from the LLM
        formatted_answers = [{
            "source": "Generated Answer",
            "page": "N/A",
            "content": llm_response["answer"],
            "score": 1.0  # The main answer has the highest relevance
        }]

        # Add citations from the retrieved chunks
        for citation in llm_response["citations"]:
            # You might want to fetch the document filename from the DB
            # For now, we'll use the document_id
            formatted_answers.append({
                "source": f"Document ID: {citation['document_id']}",
                "page": citation["page_number"],
                "content": citation["content"],
                "score": citation["score"]
            })
            
        return {"answers": formatted_answers}

    except Exception as e:
        logger.error(f"Error during RAG pipeline: {e}")
        # This will be caught by the frontend and show the "No results found" message
        raise HTTPException(status_code=500, detail=f"An error occurred while processing your query: {e}")


@router.get("/history")
def history():
    return {"queries": [{"id": 1, "question": "test"}]}

@router.get("/{query_id}")
def get_query(query_id: int):
    return {"id": query_id, "question": "test question"}

@router.post("/{query_id}/feedback")
def feedback(query_id: int, feedback: int):
    return {"message": f"Feedback {feedback} for query {query_id}"}
