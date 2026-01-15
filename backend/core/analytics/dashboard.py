# backend/core/analytics/dashboard.py
from typing import List, Dict, Any
from collections import Counter
from datetime import datetime, timedelta
import pandas as pd

class AnalyticsEngine:
    def __init__(self, db_session):
        self.db = db_session
    
    def get_document_insights(self, user_id: int) -> Dict[str, Any]:
        """Generate insights about uploaded documents"""
        from models.database import Document, Query
        
        documents = self.db.query(Document).filter(Document.user_id == user_id).all()
        queries = self.db.query(Query).filter(Query.user_id == user_id).all()
        
        # Basic statistics
        total_docs = len(documents)
        total_queries = len(queries)
        processed_docs = sum(1 for doc in documents if doc.processed)
        
        # Most active documents
        doc_query_counts = {}
        for query in queries:
            if query.document_id:
                doc_query_counts[query.document_id] = doc_query_counts.get(query.document_id, 0) + 1
        
        most_active = sorted(
            [(doc_id, count) for doc_id, count in doc_query_counts.items()],
            key=lambda x: x[1],
            reverse=True
        )[:5]
        
        # Query success rate (based on feedback)
        positive_feedback = sum(1 for q in queries if q.feedback == 1)
        negative_feedback = sum(1 for q in queries if q.feedback == -1)
        feedback_rate = (positive_feedback + negative_feedback) / total_queries if total_queries > 0 else 0
        
        return {
            "overview": {
                "total_documents": total_docs,
                "processed_documents": processed_docs,
                "total_queries": total_queries,
                "query_success_rate": positive_feedback / (positive_feedback + negative_feedback) if (positive_feedback + negative_feedback) > 0 else 0,
                "feedback_rate": feedback_rate
            },
            "most_active_documents": most_active,
            "recent_activity": self._get_recent_activity(queries)
        }
    
    def _get_recent_activity(self, queries: List) -> List[Dict[str, Any]]:
        """Get recent query activity"""
        recent = []
        last_7_days = datetime.utcnow() - timedelta(days=7)
        
        daily_counts = {}
        for query in queries:
            if query.created_at >= last_7_days:
                date_str = query.created_at.date().isoformat()
                daily_counts[date_str] = daily_counts.get(date_str, 0) + 1
        
        # Convert to list sorted by date
        for date_str, count in sorted(daily_counts.items()):
            recent.append({
                "date": date_str,
                "query_count": count
            })
        
        return recent
    
    def analyze_query_patterns(self, user_id: int) -> Dict[str, Any]:
        """Analyze patterns in user queries"""
        from models.database import Query
        
        queries = self.db.query(Query).filter(Query.user_id == user_id).all()
        
        if not queries:
            return {"error": "No queries found"}
        
        # Extract common topics
        all_questions = [q.question for q in queries]
        
        # Simple keyword extraction
        common_words = Counter()
        for question in all_questions:
            words = question.lower().split()
            common_words.update(words)
        
        # Remove common stopwords
        stopwords = {'what', 'is', 'the', 'a', 'an', 'in', 'on', 'at', 'to', 'for', 'of', 'and', 'or', 'but'}
        for word in stopwords:
            common_words.pop(word, None)
        
        top_keywords = common_words.most_common(10)
        
        # Question types analysis
        question_types = {
            "what": sum(1 for q in all_questions if q.lower().startswith('what')),
            "how": sum(1 for q in all_questions if q.lower().startswith('how')),
            "why": sum(1 for q in all_questions if q.lower().startswith('why')),
            "when": sum(1 for q in all_questions if q.lower().startswith('when')),
            "who": sum(1 for q in all_questions if q.lower().startswith('who'))
        }
        
        # Response quality
        positive = sum(1 for q in queries if q.feedback == 1)
        negative = sum(1 for q in queries if q.feedback == -1)
        no_feedback = len(queries) - positive - negative
        
        return {
            "total_queries": len(queries),
            "top_keywords": [{"word": w, "count": c} for w, c in top_keywords],
            "question_types": question_types,
            "feedback_distribution": {
                "positive": positive,
                "negative": negative,
                "no_feedback": no_feedback
            },
            "average_query_length": sum(len(q.question) for q in queries) / len(queries) if queries else 0
        }
    
    def identify_knowledge_gaps(self, user_id: int) -> List[Dict[str, Any]]:
        """Identify potential knowledge gaps based on queries"""
        from models.database import Query, Document
        
        queries = self.db.query(Query).filter(
            Query.user_id == user_id,
            Query.feedback == -1  # Negative feedback
        ).all()
        
        gaps = []
        for query in queries:
            gaps.append({
                "question": query.question,
                "document_id": query.document_id,
                "date": query.created_at.isoformat(),
                "suggestion": "Consider uploading more detailed documents on this topic"
            })
        
        return gaps[:10]  # Return top 10 gaps