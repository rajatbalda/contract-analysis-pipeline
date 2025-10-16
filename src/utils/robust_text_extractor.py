"""
Robust text extraction using multiple engines for best results
"""

import os
import logging
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime
import re

# PDF processing libraries
try:
    import fitz  # PyMuPDF - excellent for text extraction
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

try:
    import pdfplumber  # Great for tables and structured content
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    from pypdf import PdfReader  # Basic but reliable
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False

# OCR libraries
try:
    import pytesseract
    from PIL import Image
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

# DOCX processing
try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

# Text processing
try:
    from fuzzywuzzy import fuzz, process
    FUZZYWUZZY_AVAILABLE = True
except ImportError:
    FUZZYWUZZY_AVAILABLE = False


class RobustTextExtractor:
    """
    Multi-engine text extraction for maximum reliability
    """
    
    def __init__(self):
        self.logger = logging.getLogger(self.__class__.__name__)
        self.extraction_engines = self._initialize_engines()
        
    def _initialize_engines(self) -> Dict[str, bool]:
        """Check which extraction engines are available"""
        engines = {
            "pymupdf": PYMUPDF_AVAILABLE,
            "pdfplumber": PDFPLUMBER_AVAILABLE,
            "pypdf": PYPDF_AVAILABLE,
            "tesseract": TESSERACT_AVAILABLE,
            "docx": DOCX_AVAILABLE,
            "fuzzywuzzy": FUZZYWUZZY_AVAILABLE
        }
        
        available = [name for name, available in engines.items() if available]
        self.logger.info(f"Available extraction engines: {available}")
        
        return engines
    
    def extract_text(self, file_path: str) -> Dict[str, Any]:
        """
        Extract text using the best available method(s)
        
        Args:
            file_path: Path to document file
            
        Returns:
            Dictionary with extracted text and metadata
        """
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == ".pdf":
            return self._extract_pdf_text(file_path)
        elif file_ext == ".docx":
            return self._extract_docx_text(file_path)
        elif file_ext == ".txt":
            return self._extract_txt_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
    
    def _extract_pdf_text(self, file_path: str) -> Dict[str, Any]:
        """Extract text from PDF using multiple engines"""
        results = {}
        
        # Try PyMuPDF first (best for most PDFs)
        if self.extraction_engines["pymupdf"]:
            try:
                results["pymupdf"] = self._extract_with_pymupdf(file_path)
            except Exception as e:
                self.logger.warning(f"PyMuPDF extraction failed: {e}")
        
        # Try pdfplumber (great for tables and structured content)
        if self.extraction_engines["pdfplumber"]:
            try:
                results["pdfplumber"] = self._extract_with_pdfplumber(file_path)
            except Exception as e:
                self.logger.warning(f"pdfplumber extraction failed: {e}")
        
        # Try pypdf as fallback
        if self.extraction_engines["pypdf"]:
            try:
                results["pypdf"] = self._extract_with_pypdf(file_path)
            except Exception as e:
                self.logger.warning(f"pypdf extraction failed: {e}")
        
        # Try OCR if other methods fail or produce poor results
        if self.extraction_engines["tesseract"]:
            try:
                results["tesseract"] = self._extract_with_ocr(file_path)
            except Exception as e:
                self.logger.warning(f"OCR extraction failed: {e}")
        
        # Choose the best result
        best_result = self._select_best_pdf_result(results)
        
        return {
            "text": best_result["text"],
            "metadata": {
                "file_path": file_path,
                "extraction_method": best_result["method"],
                "text_length": len(best_result["text"]),
                "word_count": len(best_result["text"].split()),
                "extraction_timestamp": datetime.now().isoformat(),
                "all_methods_tried": list(results.keys()),
                "quality_score": best_result.get("quality_score", 0.0)
            }
        }
    
    def _extract_with_pymupdf(self, file_path: str) -> Dict[str, Any]:
        """Extract text using PyMuPDF (best for most PDFs)"""
        doc = fitz.open(file_path)
        text_parts = []
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            text = page.get_text()
            text_parts.append(text)
        
        doc.close()
        
        full_text = "\n".join(text_parts)
        
        return {
            "text": full_text,
            "method": "pymupdf",
            "quality_score": self._calculate_text_quality(full_text)
        }
    
    def _extract_with_pdfplumber(self, file_path: str) -> Dict[str, Any]:
        """Extract text using pdfplumber (great for tables)"""
        import pdfplumber
        
        text_parts = []
        
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                # Extract text
                text = page.extract_text()
                if text:
                    text_parts.append(text)
                
                # Extract tables (convert to text)
                tables = page.extract_tables()
                for table in tables:
                    if table:
                        table_text = self._table_to_text(table)
                        text_parts.append(table_text)
        
        full_text = "\n".join(text_parts)
        
        return {
            "text": full_text,
            "method": "pdfplumber",
            "quality_score": self._calculate_text_quality(full_text)
        }
    
    def _extract_with_pypdf(self, file_path: str) -> Dict[str, Any]:
        """Extract text using pypdf (basic but reliable)"""
        from pypdf import PdfReader
        
        reader = PdfReader(file_path)
        text_parts = []
        
        for page in reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        full_text = "\n".join(text_parts)
        
        return {
            "text": full_text,
            "method": "pypdf",
            "quality_score": self._calculate_text_quality(full_text)
        }
    
    def _extract_with_ocr(self, file_path: str) -> Dict[str, Any]:
        """Extract text using OCR (for scanned documents)"""
        import fitz
        import pytesseract
        from PIL import Image
        
        doc = fitz.open(file_path)
        text_parts = []
        
        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            
            # Convert page to image
            mat = fitz.Matrix(2, 2)  # 2x zoom for better OCR
            pix = page.get_pixmap(matrix=mat)
            img_data = pix.tobytes("png")
            
            # OCR the image
            image = Image.open(io.BytesIO(img_data))
            text = pytesseract.image_to_string(image, lang='deu+eng')  # German + English
            text_parts.append(text)
        
        doc.close()
        full_text = "\n".join(text_parts)
        
        return {
            "text": full_text,
            "method": "tesseract_ocr",
            "quality_score": self._calculate_text_quality(full_text)
        }
    
    def _extract_docx_text(self, file_path: str) -> Dict[str, Any]:
        """Extract text from DOCX files"""
        if not self.extraction_engines["docx"]:
            raise ImportError("python-docx is required for DOCX files")
        
        doc = Document(file_path)
        text_parts = []
        
        # Extract paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)
        
        # Extract tables
        for table in doc.tables:
            table_text = self._docx_table_to_text(table)
            text_parts.append(table_text)
        
        full_text = "\n".join(text_parts)
        
        return {
            "text": full_text,
            "metadata": {
                "file_path": file_path,
                "extraction_method": "docx",
                "text_length": len(full_text),
                "word_count": len(full_text.split()),
                "extraction_timestamp": datetime.now().isoformat(),
                "quality_score": self._calculate_text_quality(full_text)
            }
        }
    
    def _extract_txt_text(self, file_path: str) -> Dict[str, Any]:
        """Extract text from TXT files"""
        with open(file_path, "r", encoding="utf-8", errors="replace") as f:
            text = f.read()
        
        return {
            "text": text,
            "metadata": {
                "file_path": file_path,
                "extraction_method": "txt",
                "text_length": len(text),
                "word_count": len(text.split()),
                "extraction_timestamp": datetime.now().isoformat(),
                "quality_score": self._calculate_text_quality(text)
            }
        }
    
    def _select_best_pdf_result(self, results: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Select the best PDF extraction result"""
        if not results:
            raise Exception("No PDF extraction methods succeeded")
        
        # Sort by quality score
        sorted_results = sorted(
            results.items(), 
            key=lambda x: x[1].get("quality_score", 0), 
            reverse=True
        )
        
        best_method, best_result = sorted_results[0]
        self.logger.info(f"Selected best PDF extraction method: {best_method}")
        
        return best_result
    
    def _calculate_text_quality(self, text: str) -> float:
        """Calculate quality score for extracted text"""
        if not text or len(text.strip()) < 10:
            return 0.0
        
        score = 0.0
        
        # Length factor (longer is generally better)
        length_score = min(len(text) / 1000, 1.0) * 0.2
        score += length_score
        
        # Word density (more words per character is better)
        words = text.split()
        if len(text) > 0:
            word_density = len(words) / len(text)
            density_score = min(word_density * 10, 1.0) * 0.2
            score += density_score
        
        # Check for common contract terms
        contract_terms = [
            "vertrag", "contract", "agreement", "parties", "zwischen",
            "preis", "price", "kosten", "cost", "zahlung", "payment",
            "kündigung", "termination", "haftung", "liability"
        ]
        
        text_lower = text.lower()
        term_count = sum(1 for term in contract_terms if term in text_lower)
        term_score = min(term_count / len(contract_terms), 1.0) * 0.3
        score += term_score
        
        # Check for proper sentence structure
        sentences = re.split(r'[.!?]+', text)
        if len(sentences) > 1:
            avg_sentence_length = sum(len(s.split()) for s in sentences) / len(sentences)
            if 5 <= avg_sentence_length <= 30:  # Reasonable sentence length
                score += 0.2
        
        # Check for OCR artifacts (penalty)
        ocr_artifacts = ['@', '#', '$', '%', '^', '&', '*', '~', '`']
        artifact_count = sum(text.count(artifact) for artifact in ocr_artifacts)
        if artifact_count > len(text) * 0.01:  # More than 1% artifacts
            score -= 0.1
        
        return max(0.0, min(1.0, score))
    
    def _table_to_text(self, table: List[List[str]]) -> str:
        """Convert table to readable text"""
        if not table:
            return ""
        
        text_parts = []
        for row in table:
            if row:
                # Clean and join row elements
                clean_row = [str(cell).strip() if cell else "" for cell in row]
                text_parts.append(" | ".join(clean_row))
        
        return "\n".join(text_parts)
    
    def _docx_table_to_text(self, table) -> str:
        """Convert DOCX table to readable text"""
        text_parts = []
        
        for row in table.rows:
            row_text = []
            for cell in row.cells:
                cell_text = cell.text.strip()
                if cell_text:
                    row_text.append(cell_text)
            if row_text:
                text_parts.append(" | ".join(row_text))
        
        return "\n".join(text_parts)
    
    def clean_extracted_text(self, text: str) -> str:
        """Clean and normalize extracted text"""
        if not text:
            return ""
        
        # Fix common OCR errors
        ocr_fixes = {
            r'\bE\b': '€',  # Euro symbol
            r'\b0\b': 'O',  # Letter O vs number 0 (context dependent)
            r'\bl\b': '1',  # Letter l vs number 1 (context dependent)
            r'\b5\b': 'S',  # Letter S vs number 5 (context dependent)
        }
        
        # Fix spacing issues
        text = re.sub(r'\s+', ' ', text)  # Multiple spaces to single
        text = re.sub(r'\n\s*\n', '\n', text)  # Multiple newlines to single
        
        # Fix broken words across lines
        text = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', text)
        
        # Remove excessive whitespace
        text = re.sub(r'^\s+|\s+$', '', text, flags=re.MULTILINE)
        
        return text
