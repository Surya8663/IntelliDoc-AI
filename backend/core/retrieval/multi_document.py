# backend/core/retrieval/multi_document.py
from typing import List, Dict, Any
from qdrant_client import QdrantClient
from qdrant_client.models import Filter, FieldCondition, MatchValue
import numpy as np

class MultiDocumentRetriever:
    def __init__(self):
        self.qdrant_client = QdrantClient(host="localhost", port=6333)
    
    def retrieve_across_documents(
        self, 
        query: str, 
        document_ids: List[int] = None,
        k: int = 10
    ) -> List[Dict[str, Any]]:
        """Retrieve chunks from multiple documents"""
        from sentence_transformers import SentenceTransformer
        embedding_model = SentenceTransformer('all-mpnet-base-v2')
        
        query_embedding = embedding_model.encode(query).tolist()
        
        # Build filter if document_ids provided
        search_filter = None
        if document_ids:
            search_filter = Filter(
                should=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(value=doc_id)
                    )
                    for doc_id in document_ids
                ]
            )
        
        # Search across all or filtered documents
        search_result = self.qdrant_client.search(
            collection_name="documents",
            query_vector=query_embedding,
            query_filter=search_filter,
            limit=k * 2  # Get more for diversity
        )
        
        # Group by document and limit per document
        results_by_doc = {}
        for hit in search_result:
            doc_id = hit.payload["document_id"]
            if doc_id not in results_by_doc:
                results_by_doc[doc_id] = []
            
            if len(results_by_doc[doc_id]) < 3:  # Max 3 per document
                results_by_doc[doc_id].append({
                    "content": hit.payload["content"],
                    "page_number": hit.payload["page_number"],
                    "score": hit.score,
                    "chunk_index": hit.payload["chunk_index"],
                    "document_id": doc_id
                })
        
        # Flatten and sort
        all_results = []
        for doc_results in results_by_doc.values():
            all_results.extend(doc_results)
        
        all_results.sort(key=lambda x: x["score"], reverse=True)
        return all_results[:k]
    
    def find_contradictions(self, chunks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Simple contradiction detection (placeholder)"""
        # This is a simplified version
        # In production, you'd use an LLM to analyze contradictions
        contradictions = []
        
        # Group by document
        chunks_by_doc = {}
        for chunk in chunks:
            doc_id = chunk["document_id"]
            if doc_id not in chunks_by_doc:
                chunks_by_doc[doc_id] = []
            chunks_by_doc[doc_id].append(chunk)
        
        # Compare statements (simplified)
        if len(chunks_by_doc) >= 2:
            contradictions.append({
                "type": "cross_document",
                "message": f"Found information across {len(chunks_by_doc)} documents",
                "documents": list(chunks_by_doc.keys())
            })
        
        return contradictions