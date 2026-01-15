from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Dict, Any

from models.database import get_db, User, Document, Query

router = APIRouter()

@router.get("/overview")
async def get_overview(db: Session = Depends(get_db)):
    """Get overview analytics"""
    total_users = db.query(User).count()
    total_documents = db.query(Document).count()
    total_queries = db.query(Query).count()
    processed_docs = db.query(Document).filter(Document.processed == True).count()
    
    # Calculate success rate from feedback
    positive_feedback = db.query(Query).filter(Query.feedback == 1).count()
    total_feedback = db.query(Query).filter(Query.feedback.isnot(None)).count()
    success_rate = (positive_feedback / total_feedback * 100) if total_feedback > 0 else 0
    
    # Recent activity (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_queries = db.query(Query).filter(Query.created_at >= week_ago).count()
    recent_docs = db.query(Document).filter(Document.created_at >= week_ago).count()
    
    return {
        "overview": {
            "total_users": total_users,
            "total_documents": total_documents,
            "total_queries": total_queries,
            "processed_documents": processed_docs,
            "processing_rate": (processed_docs / total_documents * 100) if total_documents > 0 else 0,
            "success_rate": round(success_rate, 2),
            "recent_activity": {
                "queries_last_7_days": recent_queries,
                "documents_last_7_days": recent_docs
            }
        }
    }

@router.get("/documents")
async def get_document_analytics(db: Session = Depends(get_db)):
    """Get document analytics"""
    documents = db.query(Document).all()
    
    # Group by file type
    file_types = {}
    for doc in documents:
        file_type = doc.file_type or "unknown"
        file_types[file_type] = file_types.get(file_type, 0) + 1
    
    # Size statistics
    sizes = [doc.file_size for doc in documents if doc.file_size]
    avg_size = sum(sizes) / len(sizes) if sizes else 0
    
    return {
        "document_stats": {
            "total": len(documents),
            "processed": len([d for d in documents if d.processed]),
            "pending": len([d for d in documents if not d.processed]),
            "file_types": file_types,
            "size_stats": {
                "total_size_mb": sum(sizes) / (1024 * 1024) if sizes else 0,
                "average_size_kb": avg_size / 1024 if avg_size else 0,
                "largest_kb": max(sizes) / 1024 if sizes else 0,
                "smallest_kb": min(sizes) / 1024 if sizes else 0
            }
        }
    }

@router.get("/queries")
async def get_query_analytics(db: Session = Depends(get_db)):
    """Get query analytics"""
    queries = db.query(Query).all()
    
    if not queries:
        return {"query_stats": {"total": 0, "average_length": 0}}
    
    # Calculate statistics
    question_lengths = [len(q.question) for q in queries if q.question]
    avg_length = sum(question_lengths) / len(question_lengths) if question_lengths else 0
    
    # Feedback distribution
    feedback_counts = {
        "positive": len([q for q in queries if q.feedback == 1]),
        "negative": len([q for q in queries if q.feedback == -1]),
        "no_feedback": len([q for q in queries if q.feedback is None])
    }
    
    # Recent queries trend (last 30 days)
    trends = {}
    for i in range(30):
        date = datetime.utcnow() - timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")
        day_start = datetime(date.year, date.month, date.day)
        day_end = day_start + timedelta(days=1)
        
        count = db.query(Query).filter(
            Query.created_at >= day_start,
            Query.created_at < day_end
        ).count()
        
        trends[date_str] = count
    
    return {
        "query_stats": {
            "total": len(queries),
            "average_length": round(avg_length, 2),
            "feedback_distribution": feedback_counts,
            "recent_trends": trends
        }
    }

@router.get("/knowledge-gaps")
async def get_knowledge_gaps(db: Session = Depends(get_db)):
    """Identify potential knowledge gaps"""
    # Simple implementation - look for negative feedback queries
    negative_queries = db.query(Query).filter(Query.feedback == -1).all()
    
    gaps = []
    for query in negative_queries[:10]:  # Limit to top 10
        gaps.append({
            "question": query.question,
            "query_id": query.id,
            "created_at": query.created_at.isoformat() if query.created_at else None,
            "suggestion": "Consider adding more detailed documentation on this topic"
        })
    
    return {
        "knowledge_gaps": gaps,
        "total_gaps": len(gaps),
        "confidence": "high" if len(gaps) > 0 else "low"
    }
EOFcat > api/analytics.py << "EOF"
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import List, Dict, Any

from models.database import get_db, User, Document, Query

router = APIRouter()

@router.get("/overview")
async def get_overview(db: Session = Depends(get_db)):
    """Get overview analytics"""
    total_users = db.query(User).count()
    total_documents = db.query(Document).count()
    total_queries = db.query(Query).count()
    processed_docs = db.query(Document).filter(Document.processed == True).count()
    
    # Calculate success rate from feedback
    positive_feedback = db.query(Query).filter(Query.feedback == 1).count()
    total_feedback = db.query(Query).filter(Query.feedback.isnot(None)).count()
    success_rate = (positive_feedback / total_feedback * 100) if total_feedback > 0 else 0
    
    # Recent activity (last 7 days)
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_queries = db.query(Query).filter(Query.created_at >= week_ago).count()
    recent_docs = db.query(Document).filter(Document.created_at >= week_ago).count()
    
    return {
        "overview": {
            "total_users": total_users,
            "total_documents": total_documents,
            "total_queries": total_queries,
            "processed_documents": processed_docs,
            "processing_rate": (processed_docs / total_documents * 100) if total_documents > 0 else 0,
            "success_rate": round(success_rate, 2),
            "recent_activity": {
                "queries_last_7_days": recent_queries,
                "documents_last_7_days": recent_docs
            }
        }
    }

@router.get("/documents")
async def get_document_analytics(db: Session = Depends(get_db)):
    """Get document analytics"""
    documents = db.query(Document).all()
    
    # Group by file type
    file_types = {}
    for doc in documents:
        file_type = doc.file_type or "unknown"
        file_types[file_type] = file_types.get(file_type, 0) + 1
    
    # Size statistics
    sizes = [doc.file_size for doc in documents if doc.file_size]
    avg_size = sum(sizes) / len(sizes) if sizes else 0
    
    return {
        "document_stats": {
            "total": len(documents),
            "processed": len([d for d in documents if d.processed]),
            "pending": len([d for d in documents if not d.processed]),
            "file_types": file_types,
            "size_stats": {
                "total_size_mb": sum(sizes) / (1024 * 1024) if sizes else 0,
                "average_size_kb": avg_size / 1024 if avg_size else 0,
                "largest_kb": max(sizes) / 1024 if sizes else 0,
                "smallest_kb": min(sizes) / 1024 if sizes else 0
            }
        }
    }

@router.get("/queries")
async def get_query_analytics(db: Session = Depends(get_db)):
    """Get query analytics"""
    queries = db.query(Query).all()
    
    if not queries:
        return {"query_stats": {"total": 0, "average_length": 0}}
    
    # Calculate statistics
    question_lengths = [len(q.question) for q in queries if q.question]
    avg_length = sum(question_lengths) / len(question_lengths) if question_lengths else 0
    
    # Feedback distribution
    feedback_counts = {
        "positive": len([q for q in queries if q.feedback == 1]),
        "negative": len([q for q in queries if q.feedback == -1]),
        "no_feedback": len([q for q in queries if q.feedback is None])
    }
    
    # Recent queries trend (last 30 days)
    trends = {}
    for i in range(30):
        date = datetime.utcnow() - timedelta(days=i)
        date_str = date.strftime("%Y-%m-%d")
        day_start = datetime(date.year, date.month, date.day)
        day_end = day_start + timedelta(days=1)
        
        count = db.query(Query).filter(
            Query.created_at >= day_start,
            Query.created_at < day_end
        ).count()
        
        trends[date_str] = count
    
    return {
        "query_stats": {
            "total": len(queries),
            "average_length": round(avg_length, 2),
            "feedback_distribution": feedback_counts,
            "recent_trends": trends
        }
    }

@router.get("/knowledge-gaps")
async def get_knowledge_gaps(db: Session = Depends(get_db)):
    """Identify potential knowledge gaps"""
    # Simple implementation - look for negative feedback queries
    negative_queries = db.query(Query).filter(Query.feedback == -1).all()
    
    gaps = []
    for query in negative_queries[:10]:  # Limit to top 10
        gaps.append({
            "question": query.question,
            "query_id": query.id,
            "created_at": query.created_at.isoformat() if query.created_at else None,
            "suggestion": "Consider adding more detailed documentation on this topic"
        })
    
    return {
        "knowledge_gaps": gaps,
        "total_gaps": len(gaps),
        "confidence": "high" if len(gaps) > 0 else "low"
    }
