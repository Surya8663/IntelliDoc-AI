# backend/core/retrieval/bm25.py
import math
from collections import defaultdict
import re
from typing import List, Dict, Any
import pickle

class BM25:
    def __init__(self, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.documents = []
        self.doc_lengths = []
        self.avg_doc_length = 0
        self.doc_count = 0
        self.df = defaultdict(int)  # Document frequency
        self.idf = {}
        self.vocab = set()
    
    def preprocess(self, text: str) -> List[str]:
        """Simple text preprocessing"""
        text = text.lower()
        # Remove special characters but keep words
        text = re.sub(r'[^\w\s]', ' ', text)
        tokens = text.split()
        return tokens
    
    def add_document(self, document: str):
        """Add a document to the index"""
        tokens = self.preprocess(document)
        self.documents.append(tokens)
        self.doc_lengths.append(len(tokens))
        
        # Update vocabulary and document frequency
        unique_tokens = set(tokens)
        self.vocab.update(unique_tokens)
        for token in unique_tokens:
            self.df[token] += 1
        
        self.doc_count += 1
        self.avg_doc_length = sum(self.doc_lengths) / self.doc_count
    
    def build_idf(self):
        """Build Inverse Document Frequency scores"""
        for token in self.vocab:
            self.idf[token] = math.log(
                (self.doc_count - self.df[token] + 0.5) / 
                (self.df[token] + 0.5) + 1
            )
    
    def score(self, query: str, doc_index: int) -> float:
        """Calculate BM25 score for a query against a document"""
        if not self.idf:
            self.build_idf()
        
        query_tokens = self.preprocess(query)
        doc_tokens = self.documents[doc_index]
        doc_length = self.doc_lengths[doc_index]
        
        score = 0.0
        for token in query_tokens:
            if token not in self.idf:
                continue
            
            tf = doc_tokens.count(token)
            numerator = tf * (self.k1 + 1)
            denominator = tf + self.k1 * (1 - self.b + self.b * (doc_length / self.avg_doc_length))
            
            score += self.idf[token] * (numerator / denominator)
        
        return score
    
    def search(self, query: str, top_k: int = 10) -> List[Dict[str, Any]]:
        """Search documents and return top-k results"""
        scores = []
        for i in range(self.doc_count):
            score = self.score(query, i)
            scores.append((i, score))
        
        # Sort by score descending
        scores.sort(key=lambda x: x[1], reverse=True)
        
        results = []
        for i, score in scores[:top_k]:
            if score > 0:
                results.append({
                    "index": i,
                    "score": score,
                    "content": " ".join(self.documents[i][:100]) + "..."  # Preview
                })
        
        return results