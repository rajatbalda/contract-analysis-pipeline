"""
Structured text extraction from contracts
"""

import re
import os
from typing import Dict, List, Any, Optional
from datetime import datetime
from .ingestion import read_text_from_file


class StructuredContractExtractor:
    """
    Extracts structured information from contract documents
    """
    
    def __init__(self):
        self.extracted_data = {}
        self.raw_text = ""
        self.metadata = {}
    
    def extract_from_file(self, file_path: str) -> Dict[str, Any]:
        """
        Extract structured information from a contract file
        
        Args:
            file_path: Path to contract file (DOCX, PDF, TXT)
            
        Returns:
            Structured contract data
        """
        try:
            # Extract raw text
            self.raw_text = read_text_from_file(file_path)
            
            # Extract metadata
            self.metadata = self._extract_metadata(file_path)
            
            # Extract structured sections
            sections = self._extract_sections()
            
            # Extract key information
            key_info = self._extract_key_information()
            
            # Combine all data
            self.extracted_data = {
                "metadata": self.metadata,
                "raw_text": self.raw_text,
                "sections": sections,
                "key_information": key_info,
                "extraction_timestamp": datetime.now().isoformat(),
                "text_length": len(self.raw_text),
                "word_count": len(self.raw_text.split())
            }
            
            return self.extracted_data
            
        except Exception as e:
            raise Exception(f"Failed to extract contract data: {str(e)}")
    
    def _extract_metadata(self, file_path: str) -> Dict[str, Any]:
        """Extract file metadata"""
        file_name = os.path.basename(file_path)
        file_ext = os.path.splitext(file_name)[1].lower()
        
        return {
            "file_name": file_name,
            "file_extension": file_ext,
            "file_path": file_path,
            "extraction_date": datetime.now().isoformat()
        }
    
    def _extract_sections(self) -> Dict[str, str]:
        """Extract contract sections based on common patterns"""
        sections = {}
        
        # Common section patterns (German and English)
        section_patterns = {
            "parties": r"(?:zwischen|between|parties?)[^.]*?([^.]{20,200})",
            "subject": r"(?:vertragsgegenstand|contract subject|subject matter)[^.]*?([^.]{20,300})",
            "duration": r"(?:vertragslaufzeit|contract duration|term)[^.]*?([^.]{10,200})",
            "pricing": r"(?:preise?|pricing|costs?|fees?)[^.]*?([^.]{20,500})",
            "payment": r"(?:zahlungsbedingungen|payment terms|payment)[^.]*?([^.]{20,300})",
            "obligations": r"(?:pflichten|obligations|duties)[^.]*?([^.]{20,400})",
            "termination": r"(?:kündigung|termination|cancellation)[^.]*?([^.]{20,300})",
            "liability": r"(?:haftung|liability|responsibility)[^.]*?([^.]{20,300})",
            "confidentiality": r"(?:vertraulichkeit|confidentiality|non-disclosure)[^.]*?([^.]{20,300})",
            "governing_law": r"(?:gerichtsstand|governing law|jurisdiction)[^.]*?([^.]{20,200})"
        }
        
        for section_name, pattern in section_patterns.items():
            matches = re.findall(pattern, self.raw_text, re.IGNORECASE | re.DOTALL)
            if matches:
                sections[section_name] = matches[0].strip()
        
        return sections
    
    def _extract_key_information(self) -> Dict[str, Any]:
        """Extract key information using pattern matching"""
        key_info = {
            "dates": self._extract_dates(),
            "amounts": self._extract_amounts(),
            "parties": self._extract_parties(),
            "duration": self._extract_duration(),
            "prices": self._extract_prices(),
            "payment_terms": self._extract_payment_terms(),
            "termination_clauses": self._extract_termination_clauses(),
            "liability_limits": self._extract_liability_limits(),
            "confidentiality_period": self._extract_confidentiality_period(),
            "governing_law": self._extract_governing_law()
        }
        
        return key_info
    
    def _extract_dates(self) -> List[Dict[str, str]]:
        """Extract all dates from contract"""
        dates = []
        
        # Date patterns
        date_patterns = [
            r"(\d{1,2}\.\d{1,2}\.\d{2,4})",  # DD.MM.YYYY
            r"(\d{1,2}/\d{1,2}/\d{2,4})",    # DD/MM/YYYY
            r"(\d{1,2}\s+\w+\s+\d{4})",      # DD Month YYYY
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, self.raw_text)
            for match in matches:
                dates.append({
                    "date": match,
                    "context": self._get_date_context(match)
                })
        
        return dates
    
    def _extract_amounts(self) -> List[Dict[str, Any]]:
        """Extract all monetary amounts"""
        amounts = []
        
        # Amount patterns
        amount_patterns = [
            r"(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:€|euro|eur|usd|dollar)",
            r"(?:€|euro|eur|usd|dollar)\s*(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)",
        ]
        
        for pattern in amount_patterns:
            matches = re.findall(pattern, self.raw_text, re.IGNORECASE)
            for match in matches:
                try:
                    amount = float(match.replace(".", "").replace(",", "."))
                    amounts.append({
                        "amount": amount,
                        "context": self._get_amount_context(match)
                    })
                except:
                    continue
        
        return amounts
    
    def _extract_parties(self) -> List[str]:
        """Extract contracting parties"""
        parties = []
        
        # Party patterns
        party_patterns = [
            r"(?:zwischen|between)\s+([^,\n]+?)\s+(?:und|and)\s+([^,\n]+)",
            r"(?:party|partei)\s+([A-Z][^,\n]+)",
            r"([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+\([^)]*\)",
        ]
        
        for pattern in party_patterns:
            matches = re.findall(pattern, self.raw_text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    parties.extend([m.strip() for m in match if m.strip()])
                else:
                    parties.append(match.strip())
        
        return list(set(parties))
    
    def _extract_duration(self) -> Dict[str, Any]:
        """Extract contract duration"""
        duration = {}
        
        # Duration patterns
        duration_patterns = [
            r"(?:laufzeit|duration|term)[^.]*?(\d+)\s*(?:jahre?|years?|monate?|months?)",
            r"(?:für|for)\s*(\d+)\s*(?:jahre?|years?|monate?|months?)",
        ]
        
        for pattern in duration_patterns:
            matches = re.findall(pattern, self.raw_text, re.IGNORECASE)
            if matches:
                duration = {
                    "value": int(matches[0]),
                    "unit": "years" if "jahr" in pattern.lower() or "year" in pattern.lower() else "months",
                    "context": self._get_duration_context(matches[0])
                }
                break
        
        return duration
    
    def _extract_prices(self) -> List[Dict[str, Any]]:
        """Extract pricing information"""
        prices = []
        
        # Price patterns
        price_patterns = [
            r"([^.]*?)(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:€|euro|eur|usd|dollar)",
            r"([^.]*?)(?:€|euro|eur|usd|dollar)\s*(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)",
        ]
        
        for pattern in price_patterns:
            matches = re.findall(pattern, self.raw_text, re.IGNORECASE)
            for match in matches:
                try:
                    description, amount = match
                    amount_value = float(amount.replace(".", "").replace(",", "."))
                    prices.append({
                        "description": description.strip(),
                        "amount": amount_value,
                        "currency": "EUR" if "€" in amount or "euro" in amount.lower() else "USD"
                    })
                except:
                    continue
        
        return prices
    
    def _extract_payment_terms(self) -> Dict[str, Any]:
        """Extract payment terms"""
        payment_terms = {}
        
        # Payment term patterns
        patterns = [
            r"(?:zahlung|payment)[^.]*?(\d+)\s*(?:tage?|days?)",
            r"(?:innerhalb|within)\s*(\d+)\s*(?:tage?|days?)",
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, self.raw_text, re.IGNORECASE)
            if matches:
                payment_terms = {
                    "days": int(matches[0]),
                    "context": self._get_payment_context(matches[0])
                }
                break
        
        return payment_terms
    
    def _extract_termination_clauses(self) -> Dict[str, Any]:
        """Extract termination clauses"""
        termination = {}
        
        # Termination patterns
        patterns = [
            r"(?:kündigung|termination)[^.]*?(\d+)\s*(?:monate?|months?)",
            r"(?:frist|notice)[^.]*?(\d+)\s*(?:monate?|months?)",
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, self.raw_text, re.IGNORECASE)
            if matches:
                termination = {
                    "notice_period": int(matches[0]),
                    "unit": "months",
                    "context": self._get_termination_context(matches[0])
                }
                break
        
        return termination
    
    def _extract_liability_limits(self) -> Dict[str, Any]:
        """Extract liability limitations"""
        liability = {}
        
        # Liability patterns
        patterns = [
            r"(?:haftung|liability)[^.]*?(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:€|euro|eur|usd|dollar)",
            r"(?:begrenzung|limit)[^.]*?(\d{1,3}(?:\.\d{3})*(?:,\d{2})?)\s*(?:€|euro|eur|usd|dollar)",
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, self.raw_text, re.IGNORECASE)
            if matches:
                try:
                    amount = float(matches[0].replace(".", "").replace(",", "."))
                    liability = {
                        "limit": amount,
                        "currency": "EUR" if "€" in matches[0] or "euro" in matches[0].lower() else "USD"
                    }
                except:
                    continue
                break
        
        return liability
    
    def _extract_confidentiality_period(self) -> Dict[str, Any]:
        """Extract confidentiality period"""
        confidentiality = {}
        
        # Confidentiality patterns
        patterns = [
            r"(?:vertraulichkeit|confidentiality)[^.]*?(\d+)\s*(?:jahre?|years?)",
            r"(?:geheimhaltung|non-disclosure)[^.]*?(\d+)\s*(?:jahre?|years?)",
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, self.raw_text, re.IGNORECASE)
            if matches:
                confidentiality = {
                    "period": int(matches[0]),
                    "unit": "years"
                }
                break
        
        return confidentiality
    
    def _extract_governing_law(self) -> str:
        """Extract governing law"""
        # Governing law patterns
        patterns = [
            r"(?:deutsches recht|german law|deutsches gesetz)",
            r"(?:englisches recht|english law)",
            r"(?:schweizer recht|swiss law)",
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, self.raw_text, re.IGNORECASE)
            if matches:
                return matches[0]
        
        return ""
    
    def _get_date_context(self, date: str) -> str:
        """Get context around a date"""
        # Find the sentence containing the date
        sentences = re.split(r'[.!?]', self.raw_text)
        for sentence in sentences:
            if date in sentence:
                return sentence.strip()
        return ""
    
    def _get_amount_context(self, amount: str) -> str:
        """Get context around an amount"""
        sentences = re.split(r'[.!?]', self.raw_text)
        for sentence in sentences:
            if amount in sentence:
                return sentence.strip()
        return ""
    
    def _get_duration_context(self, duration: str) -> str:
        """Get context around duration"""
        sentences = re.split(r'[.!?]', self.raw_text)
        for sentence in sentences:
            if duration in sentence:
                return sentence.strip()
        return ""
    
    def _get_payment_context(self, payment: str) -> str:
        """Get context around payment terms"""
        sentences = re.split(r'[.!?]', self.raw_text)
        for sentence in sentences:
            if payment in sentence:
                return sentence.strip()
        return ""
    
    def _get_termination_context(self, termination: str) -> str:
        """Get context around termination"""
        sentences = re.split(r'[.!?]', self.raw_text)
        for sentence in sentences:
            if termination in sentence:
                return sentence.strip()
        return ""
