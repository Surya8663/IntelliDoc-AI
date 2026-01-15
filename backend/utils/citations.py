# backend/utils/citations.py
import re
from typing import List, Dict, Any

class CitationGenerator:
    @staticmethod
    def extract_exact_matches(query: str, chunk_content: str, context_chars: int = 50) -> List[Dict[str, Any]]:
        """Find exact matches of query terms in chunk with context"""
        matches = []
        query_terms = re.findall(r'\b\w+\b', query.lower())
        
        for term in query_terms:
            pattern = re.compile(re.escape(term), re.IGNORECASE)
            for match in pattern.finditer(chunk_content):
                start = max(0, match.start() - context_chars)
                end = min(len(chunk_content), match.end() + context_chars)
                context = chunk_content[start:end]
                
                matches.append({
                    "term": term,
                    "match": match.group(),
                    "context": context,
                    "position": match.start(),
                    "highlight_start": context_chars if start > 0 else match.start(),
                    "highlight_end": context_chars + len(match.group())
                })
        
        return matches
    
    @staticmethod
    def generate_citation(chunk: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Generate smart citation with highlights"""
        matches = CitationGenerator.extract_exact_matches(query, chunk["content"])
        
        return {
            "document_id": chunk["document_id"],
            "page_number": chunk["page_number"],
            "content_preview": chunk["content"][:300] + ("..." if len(chunk["content"]) > 300 else ""),
            "matches": matches[:3],  # Limit matches for UI
            "confidence": chunk.get("final_score", chunk.get("score", 0.5)),
            "chunk_index": chunk["chunk_index"]
        }
    
    @staticmethod
    def generate_export_citation(chunk: Dict[str, Any], question: str, answer: str) -> str:
        """Generate academic-style citation"""
        return f"""[{chunk['document_id']}] Page {chunk['page_number']}
Relevance: {chunk.get('final_score', 0):.2f}
Context: "{chunk['content'][:200]}..."
Question: {question}
Answer Excerpt: {answer[:100]}...
"""