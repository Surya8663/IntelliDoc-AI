# backend/core/multimodal/extractor.py
import pdfplumber
import pytesseract
from PIL import Image
import io
import base64
from typing import List, Dict, Any
import pandas as pd

class MultiModalExtractor:
    def __init__(self):
        # Configure Tesseract path if needed
        # pytesseract.pytesseract.tesseract_cmd = r'/usr/bin/tesseract'
        pass
    
    def extract_tables_from_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        """Extract tables from PDF using pdfplumber"""
        tables = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_tables = page.extract_tables()
                    
                    for table_num, table_data in enumerate(page_tables, 1):
                        if table_data and len(table_data) > 1:  # At least header + one row
                            # Convert to pandas DataFrame for easier handling
                            df = pd.DataFrame(table_data[1:], columns=table_data[0])
                            
                            tables.append({
                                "page_number": page_num,
                                "table_number": table_num,
                                "rows": len(table_data),
                                "columns": len(table_data[0]) if table_data else 0,
                                "data": table_data,
                                "dataframe": df.to_dict(orient='records'),
                                "summary": self._summarize_table(df)
                            })
        except Exception as e:
            print(f"Error extracting tables: {e}")
        
        return tables
    
    def _summarize_table(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate summary of table data"""
        summary = {
            "shape": df.shape,
            "columns": list(df.columns),
            "numeric_columns": [],
            "text_columns": []
        }
        
        for col in df.columns:
            # Check if column contains numeric data
            try:
                numeric_data = pd.to_numeric(df[col], errors='coerce')
                if numeric_data.notna().any():
                    summary["numeric_columns"].append({
                        "column": col,
                        "min": float(numeric_data.min()),
                        "max": float(numeric_data.max()),
                        "mean": float(numeric_data.mean())
                    })
            except:
                summary["text_columns"].append(col)
        
        return summary
    
    def extract_images_from_pdf(self, file_path: str) -> List[Dict[str, Any]]:
        """Extract images from PDF"""
        images = []
        
        try:
            with pdfplumber.open(file_path) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_images = page.images
                    
                    for img_num, img in enumerate(page_images, 1):
                        # Extract image data
                        if 'stream' in img:
                            image_data = {
                                "page_number": page_num,
                                "image_number": img_num,
                                "bbox": img['bbox'],
                                "width": img['width'],
                                "height": img['height'],
                                "extracted_text": self._ocr_image(img.get('stream'))
                            }
                            images.append(image_data)
        except Exception as e:
            print(f"Error extracting images: {e}")
        
        return images
    
    def _ocr_image(self, image_stream) -> str:
        """Perform OCR on image data"""
        if not image_stream:
            return ""
        
        try:
            # Convert stream to image
            image = Image.open(io.BytesIO(image_stream))
            text = pytesseract.image_to_string(image)
            return text.strip()
        except:
            return ""
    
    def analyze_chart(self, image_data: bytes, query: str = "") -> Dict[str, Any]:
        """Analyze chart images (simplified version)"""
        # Note: Full chart analysis requires GPT-4V or similar
        # This is a placeholder implementation
        
        # For now, just extract text via OCR
        ocr_text = self._ocr_image(image_data)
        
        analysis = {
            "type": "image",
            "ocr_text": ocr_text,
            "has_chart_keywords": self._detect_chart_keywords(ocr_text),
            "suggested_questions": self._generate_chart_questions(ocr_text)
        }
        
        return analysis
    
    def _detect_chart_keywords(self, text: str) -> List[str]:
        """Detect chart-related keywords"""
        chart_keywords = [
            'chart', 'graph', 'figure', 'plot',
            'bar', 'line', 'pie', 'scatter',
            'axis', 'x-axis', 'y-axis',
            'legend', 'title', 'label'
        ]
        
        detected = []
        for keyword in chart_keywords:
            if keyword.lower() in text.lower():
                detected.append(keyword)
        
        return detected
    
    def _generate_chart_questions(self, text: str) -> List[str]:
        """Generate suggested questions about chart data"""
        suggestions = []
        
        if any(word in text.lower() for word in ['percent', '%', 'percentage']):
            suggestions.append("What percentage is represented by each category?")
        
        if any(word in text.lower() for word in ['increase', 'decrease', 'trend', 'growth']):
            suggestions.append("What is the trend shown in this chart?")
        
        if any(word in text.lower() for word in ['compare', 'comparison', 'versus', 'vs']):
            suggestions.append("How do the different categories compare?")
        
        if any(word in text.lower() for word in ['total', 'sum', 'aggregate']):
            suggestions.append("What is the total value shown in this chart?")
        
        return suggestions[:3]  # Limit to 3 suggestions