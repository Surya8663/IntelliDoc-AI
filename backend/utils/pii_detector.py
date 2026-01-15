# backend/utils/pii_detector.py
import re
from typing import List, Dict, Any

class PIIDetector:
    def __init__(self):
        # Patterns for common PII
        self.patterns = {
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "phone": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            "ssn": r'\b\d{3}[-]?\d{2}[-]?\d{4}\b',
            "credit_card": r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b',
            "ip_address": r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b'
        }
    
    def detect_pii(self, text: str) -> List[Dict[str, Any]]:
        """Detect PII in text"""
        findings = []
        
        for pii_type, pattern in self.patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                findings.append({
                    "type": pii_type,
                    "value": match.group(),
                    "start": match.start(),
                    "end": match.end(),
                    "context": text[max(0, match.start()-30):match.end()+30]
                })
        
        return findings
    
    def redact_pii(self, text: str, replacement: str = "[REDACTED]") -> str:
        """Redact PII from text"""
        redacted = text
        
        for pii_type, pattern in self.patterns.items():
            redacted = re.sub(
                pattern,
                replacement,
                redacted,
                flags=re.IGNORECASE
            )
        
        return redacted
    
    def should_redact_document(self, text: str, threshold: int = 3) -> bool:
        """Determine if document should be redacted based on PII count"""
        findings = self.detect_pii(text)
        
        # Weight different types of PII
        weights = {
            "ssn": 2,
            "credit_card": 2,
            "email": 1,
            "phone": 1,
            "ip_address": 1
        }
        
        total_weight = sum(weights.get(finding["type"], 1) for finding in findings)
        return total_weight >= threshold