# backend/core/temporal/temporal_analyzer.py
import re
from datetime import datetime
from typing import List, Dict, Any
from dateutil import parser

class TemporalAnalyzer:
    def __init__(self):
        self.date_patterns = [
            r'\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b',  # DD-MM-YYYY
            r'\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b',    # YYYY-MM-DD
            r'\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}\b',  # Month DD, YYYY
            r'\b\d{1,2} (?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{4}\b',    # DD Month YYYY
            r'\bQ[1-4] \d{4}\b',  # Quarter references
            r'\b\d{4}\b',  # Year only
        ]
    
    def extract_dates(self, text: str) -> List[Dict[str, Any]]:
        """Extract and parse dates from text"""
        dates = []
        
        for pattern in self.date_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                date_str = match.group()
                try:
                    parsed_date = parser.parse(date_str, fuzzy=True)
                    dates.append({
                        "text": date_str,
                        "parsed": parsed_date.isoformat(),
                        "position": match.start(),
                        "context": text[max(0, match.start()-50):match.end()+50]
                    })
                except:
                    continue
        
        return dates
    
    def extract_temporal_expressions(self, text: str) -> List[str]:
        """Extract temporal expressions like 'last year', 'next quarter'"""
        expressions = []
        temporal_patterns = [
            r'\blast (?:year|month|quarter|week)\b',
            r'\bnext (?:year|month|quarter|week)\b',
            r'\bprevious (?:year|month|quarter)\b',
            r'\bcurrent (?:year|month|quarter)\b',
            r'\bfiscal year \d{4}\b',
            r'\bcalendar year \d{4}\b',
            r'\bover the past (?:year|month|quarter)\b',
            r'\bin the coming (?:year|month|quarter)\b'
        ]
        
        for pattern in temporal_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            expressions.extend(matches)
        
        return expressions
    
    def analyze_temporal_query(self, query: str) -> Dict[str, Any]:
        """Analyze query for temporal intent"""
        dates = self.extract_dates(query)
        expressions = self.extract_temporal_expressions(query)
        
        temporal_keywords = [
            'change', 'changed', 'evolution', 'evolved',
            'trend', 'over time', 'historical', 'history',
            'progress', 'development', 'growth', 'decline',
            'before', 'after', 'since', 'until'
        ]
        
        has_temporal_intent = any(
            keyword in query.lower() 
            for keyword in temporal_keywords
        ) or bool(dates) or bool(expressions)
        
        return {
            "has_temporal_intent": has_temporal_intent,
            "extracted_dates": dates,
            "temporal_expressions": expressions,
            "time_periods": self._infer_time_periods(query)
        }
    
    def _infer_time_periods(self, query: str) -> List[str]:
        """Infer time periods mentioned in query"""
        periods = []
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['year', 'annual']):
            periods.append('yearly')
        if any(word in query_lower for word in ['quarter', 'q1', 'q2', 'q3', 'q4']):
            periods.append('quarterly')
        if any(word in query_lower for word in ['month', 'monthly']):
            periods.append('monthly')
        if any(word in query_lower for word in ['week', 'weekly']):
            periods.append('weekly')
        
        return periods
    
    def build_timeline(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Build timeline from multiple documents"""
        timeline = []
        
        for doc in documents:
            doc_dates = self.extract_dates(doc.get('content', ''))
            if doc_dates:
                # Use the earliest date in document as reference
                sorted_dates = sorted(
                    doc_dates,
                    key=lambda x: x['parsed']
                )
                
                timeline.append({
                    "document_id": doc.get('id'),
                    "title": doc.get('filename', 'Unknown'),
                    "primary_date": sorted_dates[0]['parsed'],
                    "all_dates": [d['parsed'] for d in doc_dates],
                    "date_contexts": [d['context'] for d in doc_dates[:3]]  # First 3 dates
                })
        
        # Sort timeline chronologically
        timeline.sort(key=lambda x: x['primary_date'])
        
        return timeline