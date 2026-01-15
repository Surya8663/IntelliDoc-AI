# backend/core/generation/llm_integration.py
import os
from typing import List, Dict, Any
import httpx
from loguru import logger

class LLMClient:
    def __init__(self):
        # Groq API configuration
        self.groq_api_key = os.getenv("GROQ_API_KEY")
        self.groq_url = "https://api.groq.com/openai/v1/chat/completions"
        
        # Gemini API as fallback
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.gemini_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-pro:generateContent"
        
        # Ollama for local development
        self.ollama_url = "http://localhost:11434/api/generate"
    
    async def generate_with_groq(self, prompt: str, context: str) -> str:
        """Generate answer using Groq's Llama 3.1"""
        headers = {
            "Authorization": f"Bearer {self.groq_api_key}",
            "Content-Type": "application/json"
        }
        
        full_prompt = f"""Context from documents:
{context}

Question: {prompt}

Based ONLY on the provided context, answer the question. If the answer cannot be found in the context, say "I cannot find this information in the provided documents."

Answer: """
        
        payload = {
            "model": "llama3-8b-8192",
            "messages": [
                {"role": "system", "content": "You are a helpful assistant that answers questions based on provided document context."},
                {"role": "user", "content": full_prompt}
            ],
            "temperature": 0.1,
            "max_tokens": 500
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(self.groq_url, headers=headers, json=payload)
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"]
        except Exception as e:
            logger.error(f"Groq API error: {e}")
            raise
    
    async def generate_with_ollama(self, prompt: str, context: str) -> str:
        """Fallback to local Ollama"""
        full_prompt = f"""Context: {context}\n\nQuestion: {prompt}\n\nAnswer:"""
        
        payload = {
            "model": "llama3.1:8b",
            "prompt": full_prompt,
            "stream": False
        }
        
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(self.ollama_url, json=payload)
                response.raise_for_status()
                result = response.json()
                return result["response"]
        except Exception as e:
            logger.error(f"Ollama error: {e}")
            return "Error generating response."
    
    async def generate_answer(self, question: str, retrieved_chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Main generation function with citations"""
        # Combine retrieved chunks into context
        context_parts = []
        for i, chunk in enumerate(retrieved_chunks):
            context_parts.append(f"[Source {i+1}, Page {chunk['page_number']}]: {chunk['content']}")
        
        context = "\n\n".join(context_parts)
        
        # Generate answer
        try:
            answer = await self.generate_with_groq(question, context)
        except:
            logger.warning("Groq failed, falling back to Ollama")
            answer = await self.generate_with_ollama(question, context)
        
        # Extract citations
        citations = []
        for chunk in retrieved_chunks:
            citations.append({
                "content": chunk["content"][:200] + "...",  # Preview
                "page_number": chunk["page_number"],
                "score": chunk.get("hybrid_score", 0.5),
                "document_id": chunk["document_id"]
            })
        
        return {
            "answer": answer,
            "citations": citations,
            "sources_used": len(retrieved_chunks)
        }