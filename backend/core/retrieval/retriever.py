# backend/core/retrieval/retriever.py
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
import numpy as np

class HybridRetriever:
    def __init__(self):
        self.embedding_model = SentenceTransformer('all-mpnet-base-v2')
        self.qdrant_client = QdrantClient(host="localhost", port=6333)
    
    def dense_retrieval(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Vector similarity search"""
        query_embedding = self.embedding_model.encode(query).tolist()
        
        search_result = self.qdrant_client.search(
            collection_name="documents",
            query_vector=query_embedding,
            limit=k
        )
        
        results = []
        for hit in search_result:
            results.append({
                "content": hit.payload["content"],
                "page_number": hit.payload["page_number"],
                "score": hit.score,
                "chunk_index": hit.payload["chunk_index"],
                "document_id": hit.payload["document_id"]
            })
        
        return results
    
    def keyword_search(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Simple keyword matching (placeholder for BM25)"""
        # For now, we'll use Qdrant's payload filtering
        # In Phase 2, we'll implement proper BM25
        words = query.lower().split()
        
        all_results = []
        for word in words[:3]:  # Limit to 3 keywords
            search_result = self.qdrant_client.scroll(
                collection_name="documents",
                scroll_filter=Filter(
                    must=[
                        FieldCondition(
                            key="content",
                            match=MatchValue(value=word)
                        )
                    ]
                ),
                limit=k
            )
            
            for point in search_result[0]:
                all_results.append({
                    "content": point.payload["content"],
                    "page_number": point.payload["page_number"],
                    "score": 0.5,  # Placeholder score
                    "chunk_index": point.payload["chunk_index"],
                    "document_id": point.payload["document_id"]
                })
        
        # Deduplicate and sort
        seen = set()
        unique_results = []
        for result in all_results:
            key = (result["document_id"], result["chunk_index"])
            if key not in seen:
                seen.add(key)
                unique_results.append(result)
        
        return unique_results[:k]
    
    def hybrid_search(self, query: str, k: int = 5, alpha: float = 0.7) -> List[Dict[str, Any]]:
        """Combine dense and sparse retrieval"""
        dense_results = self.dense_retrieval(query, k*2)
        keyword_results = self.keyword_search(query, k*2)
        
        # Combine scores (simple weighted average)
        all_results = {}
        
        for result in dense_results:
            key = (result["document_id"], result["chunk_index"])
            all_results[key] = {
                **result,
                "hybrid_score": result["score"] * alpha
            }
        
        for result in keyword_results:
            key = (result["document_id"], result["chunk_index"])
            if key in all_results:
                all_results[key]["hybrid_score"] += result["score"] * (1 - alpha)
            else:
                all_results[key] = {
                    **result,
                    "hybrid_score": result["score"] * (1 - alpha)
                }
        
        # Sort by hybrid score
        sorted_results = sorted(
            all_results.values(),
            key=lambda x: x["hybrid_score"],
            reverse=True
        )
        
        return sorted_results[:k]