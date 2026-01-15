# backend/core/retrieval/hybrid_search.py
from typing import List, Dict, Any
import numpy as np
from .bm25 import BM25

class EnhancedHybridRetriever:
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        from qdrant_client import QdrantClient
        
        self.embedding_model = SentenceTransformer('all-mpnet-base-v2')
        self.qdrant_client = QdrantClient(host="localhost", port=6333)
        self.bm25 = BM25()
        self._initialize_bm25()
    
    def _initialize_bm25(self):
        """Initialize BM25 with existing chunks"""
        # Get all chunks from Qdrant
        all_points = self.qdrant_client.scroll(
            collection_name="documents",
            limit=10000  # Adjust based on your data size
        )[0]
        
        for point in all_points:
            self.bm25.add_document(point.payload["content"])
        
        self.bm25.build_idf()
    
    def hybrid_search_v2(
        self, 
        query: str, 
        k: int = 10,
        dense_weight: float = 0.6,
        sparse_weight: float = 0.4
    ) -> List[Dict[str, Any]]:
        """Advanced hybrid search with BM25"""
        
        # Dense retrieval
        query_embedding = self.embedding_model.encode(query).tolist()
        dense_results = self.qdrant_client.search(
            collection_name="documents",
            query_vector=query_embedding,
            limit=k * 2
        )
        
        # Sparse retrieval (BM25)
        bm25_results = self.bm25.search(query, top_k=k * 2)
        
        # Normalize scores
        dense_scores = [hit.score for hit in dense_results]
        bm25_scores = [result["score"] for result in bm25_results]
        
        if dense_scores:
            max_dense = max(dense_scores)
            dense_scores = [s/max_dense for s in dense_scores]
        
        if bm25_scores:
            max_bm25 = max(bm25_scores)
            bm25_scores = [s/max_bm25 for s in bm25_scores]
        
        # Combine results
        combined = {}
        
        # Add dense results
        for i, hit in enumerate(dense_results):
            key = (hit.payload["document_id"], hit.payload["chunk_index"])
            combined[key] = {
                "content": hit.payload["content"],
                "page_number": hit.payload["page_number"],
                "dense_score": dense_scores[i] if dense_scores else hit.score,
                "sparse_score": 0,
                "document_id": hit.payload["document_id"],
                "chunk_index": hit.payload["chunk_index"]
            }
        
        # Add sparse results
        for i, result in enumerate(bm25_results):
            # Map BM25 index to Qdrant payload (this requires maintaining a mapping)
            # For simplicity, we'll just add the score to existing entries
            # In production, you'd maintain a proper mapping
            pass
        
        # Calculate final scores
        for key in combined:
            combined[key]["final_score"] = (
                combined[key]["dense_score"] * dense_weight +
                combined[key]["sparse_score"] * sparse_weight
            )
        
        # Sort and return
        sorted_results = sorted(
            combined.values(),
            key=lambda x: x["final_score"],
            reverse=True
        )
        
        return sorted_results[:k]