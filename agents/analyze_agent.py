import re
from datetime import datetime
from typing import Dict, Any, List, Optional
from decimal import Decimal

from .base_agent import BaseAgent


class AnalyzeAgent(BaseAgent):
    """Agent responsible for analyzing and extracting structured data from OCR text."""
    
    def __init__(self):
        super().__init__("AnalyzeAgent")
        
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze OCR text and extract structured receipt data."""
        try:
            extracted_text = data.get('extracted_text', '')
            if not extracted_text:
                self.log_warning("No text to analyze - creating empty analysis result")
                return self._create_empty_analysis_result(data)
            
            self.log_info("Starting receipt analysis")
            
            # Extract structured data
            receipt_data = {
                'vendor_name': self._extract_vendor_name(extracted_text),
                'date': self._extract_date(extracted_text),
                'total_amount': self._extract_total_amount(extracted_text),
                'tax_amount': self._extract_tax_amount(extracted_text),
                'subtotal': self._extract_subtotal(extracted_text),
                'items': self._extract_items(extracted_text),
                'receipt_number': self._extract_receipt_number(extracted_text),
                'payment_method': self._extract_payment_method(extracted_text),
                'confidence_score': data.get('confidence_score', 0.0)
            }
            
            # Calculate derived fields
            receipt_data['item_count'] = len(receipt_data['items'])
            receipt_data['category'] = self._categorize_receipt(receipt_data)
            
            # Convert Decimal objects to strings for JSON serialization
            receipt_data = self._convert_decimals_to_strings(receipt_data)
            
            result = {
                'original_data': data,
                'extracted_data': receipt_data,
                'processing_status': 'success',
                'extraction_quality': self._assess_extraction_quality(receipt_data)
            }
            
            self.log_info(f"Successfully analyzed receipt: {receipt_data['vendor_name']}")
            return result
            
        except Exception as e:
            self.log_error("Failed to analyze receipt", e)
            return {
                'original_data': data,
                'error': str(e),
                'processing_status': 'failed'
            }
    
    def _create_empty_analysis_result(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create an empty analysis result when no text is available."""
        empty_receipt_data = {
            'vendor_name': 'Unknown Vendor',
            'date': None,
            'total_amount': None,
            'tax_amount': None,
            'subtotal': None,
            'items': [],
            'receipt_number': None,
            'payment_method': 'Unknown',
            'confidence_score': data.get('confidence_score', 0.0),
            'item_count': 0,
            'category': 'unknown'
        }
        
        result = {
            'original_data': data,
            'extracted_data': empty_receipt_data,
            'processing_status': 'success',
            'extraction_quality': 'LOW',
            'analysis_notes': [
                'No text was extracted from the document',
                'Document may be empty, corrupted, or contain only images',
                'Manual review required for data extraction'
            ]
        }
        
        self.log_info("Created empty analysis result")
        return result
    
    def _extract_vendor_name(self, text: str) -> str:
        """Extract vendor/store name from receipt text."""
        # Look for common patterns at the top of receipts
        lines = text.split('\n')[:10]  # Check first 10 lines
        
        for line in lines:
            line = line.strip()
            if line and len(line) > 2 and len(line) < 50:
                # Remove common receipt words
                cleaned = re.sub(r'\b(RECEIPT|INVOICE|TOTAL|SUBTOTAL|TAX)\b', 
                               '', line, flags=re.IGNORECASE)
                if cleaned.strip():
                    return cleaned.strip()
        
        return "Unknown Vendor"
    
    def _extract_date(self, text: str) -> Optional[str]:
        """Extract date from receipt text."""
        # Multiple date patterns
        date_patterns = [
            r'\b(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})\b',  # MM/DD/YYYY
            r'\b(\d{4})[/-](\d{1,2})[/-](\d{1,2})\b',    # YYYY/MM/DD
            r'\b(\w{3})\s+(\d{1,2}),?\s+(\d{4})\b',      # Jan 15, 2024
        ]
        
        for pattern in date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return str(matches[0])
        
        return None
    
    def _extract_total_amount(self, text: str) -> Optional[Decimal]:
        """Extract total amount from receipt text."""
        # Look for total amount patterns
        total_patterns = [
            r'\bTOTAL[:\s]*\$?(\d+\.\d{2})\b',
            r'\bAMOUNT[:\s]*\$?(\d+\.\d{2})\b',
            r'\bDUE[:\s]*\$?(\d+\.\d{2})\b',
            r'\$(\d+\.\d{2})\s*$',  # Amount at end of line
        ]
        
        for pattern in total_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                try:
                    return Decimal(matches[-1])  # Take the last match
                except:
                    continue
        
        return None
    
    def _extract_tax_amount(self, text: str) -> Optional[Decimal]:
        """Extract tax amount from receipt text."""
        tax_patterns = [
            r'\bTAX[:\s]*\$?(\d+\.\d{2})\b',
            r'\bSALES\s+TAX[:\s]*\$?(\d+\.\d{2})\b',
        ]
        
        for pattern in tax_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                try:
                    return Decimal(matches[0])
                except:
                    continue
        
        return None
    
    def _extract_subtotal(self, text: str) -> Optional[Decimal]:
        """Extract subtotal amount from receipt text."""
        subtotal_patterns = [
            r'\bSUBTOTAL[:\s]*\$?(\d+\.\d{2})\b',
            r'\bSUB\s+TOTAL[:\s]*\$?(\d+\.\d{2})\b',
        ]
        
        for pattern in subtotal_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                try:
                    return Decimal(matches[0])
                except:
                    continue
        
        return None
    
    def _extract_items(self, text: str) -> List[Dict[str, Any]]:
        """Extract individual items from receipt text."""
        items = []
        lines = text.split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for item patterns (description + price)
            item_match = re.match(r'^(.+?)\s+\$?(\d+\.\d{2})$', line)
            if item_match:
                description = item_match.group(1).strip()
                price = item_match.group(2)
                
                # Skip if it looks like a total/subtotal line
                if re.search(r'\b(TOTAL|SUBTOTAL|TAX)\b', description, 
                           re.IGNORECASE):
                    continue
                
                try:
                    items.append({
                        'description': description,
                        'price': Decimal(price),
                        'quantity': 1
                    })
                except:
                    continue
        
        return items
    
    def _extract_receipt_number(self, text: str) -> Optional[str]:
        """Extract receipt/invoice number."""
        receipt_patterns = [
            r'\bRECEIPT[:\s]*#?(\d+)\b',
            r'\bINVOICE[:\s]*#?(\d+)\b',
            r'\bTRANS[:\s]*#?(\d+)\b',
        ]
        
        for pattern in receipt_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                return matches[0]
        
        return None
    
    def _extract_payment_method(self, text: str) -> str:
        """Extract payment method from receipt text."""
        payment_keywords = {
            'CASH': ['CASH', 'PAID CASH'],
            'CREDIT': ['CREDIT', 'VISA', 'MASTERCARD', 'AMEX'],
            'DEBIT': ['DEBIT', 'DEBIT CARD'],
            'CHECK': ['CHECK', 'CHEQUE'],
        }
        
        text_upper = text.upper()
        for method, keywords in payment_keywords.items():
            if any(keyword in text_upper for keyword in keywords):
                return method
        
        return "UNKNOWN"
    
    def _categorize_receipt(self, receipt_data: Dict[str, Any]) -> str:
        """Categorize receipt based on vendor and items."""
        vendor = receipt_data['vendor_name'].upper()
        
        # Simple categorization based on vendor name
        if any(word in vendor for word in ['RESTAURANT', 'CAFE', 'PIZZA', 'BURGER']):
            return 'FOOD_DINING'
        elif any(word in vendor for word in ['GAS', 'SHELL', 'EXXON', 'MOBIL']):
            return 'FUEL'
        elif any(word in vendor for word in ['WALMART', 'TARGET', 'COSTCO']):
            return 'RETAIL'
        elif any(word in vendor for word in ['AMAZON', 'EBAY']):
            return 'ONLINE_SHOPPING'
        else:
            return 'OTHER'
    
    def _assess_extraction_quality(self, receipt_data: Dict[str, Any]) -> str:
        """Assess the quality of extracted data."""
        score = 0
        
        if receipt_data['vendor_name'] != "Unknown Vendor":
            score += 1
        if receipt_data['date']:
            score += 1
        if receipt_data['total_amount']:
            score += 1
        if receipt_data['items']:
            score += 1
        
        if score >= 3:
            return "HIGH"
        elif score >= 2:
            return "MEDIUM"
        else:
            return "LOW"
    
    def _convert_decimals_to_strings(self, data: Any) -> Any:
        """Convert Decimal objects to strings for JSON serialization."""
        if isinstance(data, Decimal):
            return str(data)
        elif isinstance(data, dict):
            return {key: self._convert_decimals_to_strings(value) for key, value in data.items()}
        elif isinstance(data, list):
            return [self._convert_decimals_to_strings(item) for item in data]
        else:
            return data 