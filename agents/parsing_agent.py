import re
import json
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
from decimal import Decimal, InvalidOperation
import logging

from .base_agent import BaseAgent


class ParsingAgent(BaseAgent):
    """Agent responsible for parsing OCR text into structured dataset with specific fields."""
    
    def __init__(self):
        super().__init__("ParsingAgent")
        self._initialize_regex_patterns()
        
    def _initialize_regex_patterns(self):
        """Initialize regex patterns for extracting specific fields."""
        # Invoice/Receipt number patterns
        self.invoice_patterns = [
            r'(?i)(?:invoice|receipt|bill|order)\s*(?:no|number|#|num)?[:\s]*([A-Z0-9\-_/]+)',
            r'(?i)(?:inv|rec|ord)\s*#?\s*([A-Z0-9\-_/]+)',
            r'(?i)(?:number|no|#)\s*([A-Z0-9\-_/]{6,})',
            r'(?i)(?:transaction|txn|ref)\s*(?:id|number|#)?[:\s]*([A-Z0-9\-_/]+)'
        ]
        
        # Country patterns
        self.country_patterns = [
            r'(?i)(?:country|nation|state):\s*([A-Za-z\s]+)',
            r'(?i)(?:address|location)[^:]*:\s*[^,]*,\s*([A-Za-z\s]+)(?:\s+\d{5}|\s+[A-Z]{2})?',
            r'(?i)(?:postal|zip)\s*code[^:]*:\s*\d+\s*([A-Za-z\s]+)',
            r'(?i)(?:united\s+kingdom|germany|france|italy|spain|netherlands|belgium|austria|switzerland|denmark|sweden|norway|finland|poland|czech\s+republic|hungary|romania|bulgaria|croatia|slovenia|slovakia|lithuania|latvia|estonia|ireland|portugal|greece|cyprus|malta|luxembourg)'
        ]
        
        # Amount patterns
        self.amount_patterns = {
            'subtotal': [
                r'(?i)(?:subtotal|sub\s*total|sub\s*-?\s*total)[^:]*:?\s*([€$£¥]?\s*\d+[.,]\d{2})',
                r'(?i)(?:subtotal|sub\s*total)[^:]*:?\s*([€$£¥]?\s*\d+[.,]\d{2})',
                r'(?i)(?:net\s*amount|net\s*total)[^:]*:?\s*([€$£¥]?\s*\d+[.,]\d{2})'
            ],
            'vat_amount': [
                r'(?i)(?:vat|tax|gst|hst|pst|qst)\s*(?:amount|total)[^:]*:?\s*([€$£¥]?\s*\d+[.,]\d{2})',
                r'(?i)(?:vat|tax|gst|hst|pst|qst)[^:]*:?\s*([€$£¥]?\s*\d+[.,]\d{2})',
                r'(?i)(?:value\s*added\s*tax|goods\s*and\s*services\s*tax)[^:]*:?\s*([€$£¥]?\s*\d+[.,]\d{2})'
            ],
            'total': [
                r'(?i)(?:total\s*amount|grand\s*total|final\s*total|amount\s*due)[^:]*:?\s*([€$£¥]?\s*\d+[.,]\d{2})',
                r'(?i)(?:total|amount)[^:]*:?\s*([€$£¥]?\s*\d+[.,]\d{2})',
                r'(?i)(?:balance\s*due|amount\s*payable)[^:]*:?\s*([€$£¥]?\s*\d+[.,]\d{2})'
            ]
        }
        
        # VAT ID patterns
        self.vat_id_patterns = [
            r'(?i)(?:vat|tax|gst|hst|pst|qst)\s*(?:number|id|registration|reg|no)[^:]*:?\s*([A-Z]{2}\d{9,15})',
            r'(?i)(?:vat|tax|gst|hst|pst|qst)\s*(?:number|id|registration|reg|no)[^:]*:?\s*([A-Z]{2}\s*\d{9,15})',
            r'(?i)(?:business\s*number|tax\s*id|registration\s*number)[^:]*:?\s*([A-Z]{2}\d{9,15})',
            r'(?i)(?:company\s*registration|corporate\s*id)[^:]*:?\s*([A-Z]{2}\d{9,15})'
        ]
        
        # VAT percentage patterns
        self.vat_percent_patterns = [
            r'(?i)vat\s*\((\d+(?:[.,]\d+)?)%\)',
            r'(?i)gst\s*\((\d+(?:[.,]\d+)?)%\)',
            r'(?i)(?:vat|tax|gst|hst|pst|qst)\s*(?:rate|percentage|%)[^:]*:?\s*(\d+(?:[.,]\d+)?)\s*%',
            r'(?i)(?:vat|tax|gst|hst|pst|qst)[^:]*:?\s*(\d+(?:[.,]\d+)?)\s*%',
            r'(?i)(?:rate|percentage|%)[^:]*:?\s*(\d+(?:[.,]\d+)?)\s*%',
            r'(?i)(?:standard\s*rate|reduced\s*rate)[^:]*:?\s*(\d+(?:[.,]\d+)?)\s*%'
        ]
        
        # Address patterns
        self.address_patterns = [
            r'(?i)(?:address|location|billing\s*address|shipping\s*address)[^:]*:?\s*([^,\n]+(?:,[^,\n]+)*)',
            r'(?i)(?:company|business|vendor)[^:]*\n([^,\n]+(?:,[^,\n]+)*)',
            r'(?i)(?:street|road|avenue|boulevard)[^:]*:?\s*([^,\n]+(?:,[^,\n]+)*)',
            r'(?i)(?:postal|zip|mailing)[^:]*:?\s*([^,\n]+(?:,[^,\n]+)*)',
            r'(?i)(?:[A-Za-z\s]+)\s+(?:Ltd|Inc|Corp|LLC|GmbH|SARL|BV|NV|SpA|SAS|SRL|Kft|SRO|DOO|AS|Oy|AB|A/S|ApS|SIA|UAB|VšĮ|SIA|UAB|VšĮ)\s*\n([^,\n]+(?:,[^,\n]+)*)'
        ]
        
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Parse OCR text into structured dataset with specific fields."""
        try:
            extracted_text = data.get('extracted_text', '')
            if not extracted_text:
                self.log_warning("No text to parse - creating empty parsing result")
                return self._create_empty_parsing_result(data)
            
            self.log_info("Starting structured data parsing")
            
            # Extract all required fields
            parsed_data = {
                'invoice_number': self._extract_invoice_number(extracted_text),
                'country': self._extract_country(extracted_text),
                'subtotal_amount': self._extract_subtotal_amount(extracted_text),
                'vat_id_number': self._extract_vat_id_number(extracted_text),
                'vat_percentage': self._extract_vat_percentage(extracted_text),
                'vat_amount': self._extract_vat_amount(extracted_text),
                'total_amount': self._extract_total_amount(extracted_text),
                'address': self._extract_address(extracted_text),
                'confidence_score': data.get('confidence_score', 0.0),
                'parsing_confidence': self._calculate_parsing_confidence(extracted_text)
            }
            
            # Validate and cross-reference data
            parsed_data = self._validate_and_cross_reference(parsed_data, extracted_text)
            
            # Convert Decimal objects to strings for JSON serialization
            parsed_data = self._convert_decimals_to_strings(parsed_data)
            
            result = {
                'original_data': data,
                'parsed_data': parsed_data,
                'processing_status': 'success',
                'parsing_quality': self._assess_parsing_quality(parsed_data),
                'extraction_notes': self._generate_extraction_notes(parsed_data, extracted_text)
            }
            
            self.log_info(f"Successfully parsed data: Invoice {parsed_data['invoice_number']}")
            return result
            
        except Exception as e:
            self.log_error("Failed to parse receipt data", e)
            return {
                'original_data': data,
                'error': str(e),
                'processing_status': 'failed'
            }
    
    def _create_empty_parsing_result(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create an empty parsing result when no text is available."""
        empty_parsed_data = {
            'invoice_number': None,
            'country': None,
            'subtotal_amount': None,
            'vat_id_number': None,
            'vat_percentage': None,
            'vat_amount': None,
            'total_amount': None,
            'address': None,
            'confidence_score': data.get('confidence_score', 0.0),
            'parsing_confidence': 0.0
        }
        
        result = {
            'original_data': data,
            'parsed_data': empty_parsed_data,
            'processing_status': 'success',
            'parsing_quality': 'LOW',
            'extraction_notes': [
                'No text was extracted from the document',
                'Document may be empty, corrupted, or contain only images',
                'Manual review required for data extraction'
            ]
        }
        
        self.log_info("Created empty parsing result")
        return result
    
    def _extract_invoice_number(self, text: str) -> Optional[str]:
        """Extract invoice/receipt number using regex patterns."""
        for pattern in self.invoice_patterns:
            match = re.search(pattern, text)
            if match:
                invoice_num = match.group(1).strip()
                if len(invoice_num) >= 3:  # Minimum length validation
                    return invoice_num
        return None
    
    def _extract_country(self, text: str) -> Optional[str]:
        """Extract country information using regex patterns."""
        for pattern in self.country_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    country = match.group(1).strip()
                    if len(country) >= 2:  # Minimum length validation
                        return country.title()
                except IndexError:
                    # For patterns without capture groups, use the full match
                    country = match.group(0).strip()
                    if len(country) >= 2:
                        return country.title()
        return None
    
    def _extract_subtotal_amount(self, text: str) -> Optional[Decimal]:
        """Extract subtotal amount using regex patterns."""
        return self._extract_amount(text, self.amount_patterns['subtotal'])
    
    def _extract_vat_amount(self, text: str) -> Optional[Decimal]:
        """Extract VAT amount using regex patterns."""
        return self._extract_amount(text, self.amount_patterns['vat_amount'])
    
    def _extract_total_amount(self, text: str) -> Optional[Decimal]:
        """Extract total amount using regex patterns."""
        return self._extract_amount(text, self.amount_patterns['total'])
    
    def _extract_amount(self, text: str, patterns: List[str]) -> Optional[Decimal]:
        """Extract amount using provided patterns."""
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                amount_str = match.group(1).strip()
                try:
                    # Clean up the amount string
                    amount_str = re.sub(r'[€$£¥\s]', '', amount_str)
                    amount_str = amount_str.replace(',', '.')
                    return Decimal(amount_str)
                except (InvalidOperation, ValueError):
                    continue
        return None
    
    def _extract_vat_id_number(self, text: str) -> Optional[str]:
        """Extract VAT ID number using regex patterns."""
        for pattern in self.vat_id_patterns:
            match = re.search(pattern, text)
            if match:
                vat_id = match.group(1).strip()
                if len(vat_id) >= 10:  # Minimum length validation
                    return vat_id
        return None
    
    def _extract_vat_percentage(self, text: str) -> Optional[Decimal]:
        """Extract VAT percentage using regex patterns."""
        for pattern in self.vat_percent_patterns:
            match = re.search(pattern, text)
            if match:
                percent_str = match.group(1).strip()
                try:
                    percent_str = percent_str.replace(',', '.')
                    return Decimal(percent_str)
                except (InvalidOperation, ValueError):
                    continue
        return None
    
    def _extract_address(self, text: str) -> Optional[str]:
        """Extract address using regex patterns."""
        for pattern in self.address_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    address = match.group(1).strip()
                    if len(address) >= 10:  # Minimum length validation
                        return address
                except IndexError:
                    # For patterns without capture groups, use the full match
                    address = match.group(0).strip()
                    if len(address) >= 10:
                        return address
        return None
    
    def _calculate_parsing_confidence(self, text: str) -> float:
        """Calculate confidence score for parsing based on field extraction success."""
        fields = [
            self._extract_invoice_number(text),
            self._extract_country(text),
            self._extract_subtotal_amount(text),
            self._extract_vat_id_number(text),
            self._extract_vat_percentage(text),
            self._extract_vat_amount(text),
            self._extract_total_amount(text),
            self._extract_address(text)
        ]
        
        extracted_count = sum(1 for field in fields if field is not None)
        return extracted_count / len(fields)
    
    def _validate_and_cross_reference(self, parsed_data: Dict[str, Any], text: str) -> Dict[str, Any]:
        """Validate and cross-reference parsed data for consistency."""
        # Validate VAT calculations if both percentage and amounts are available
        if (parsed_data['vat_percentage'] and parsed_data['subtotal_amount'] and 
            parsed_data['vat_amount']):
            expected_vat = parsed_data['subtotal_amount'] * (parsed_data['vat_percentage'] / 100)
            actual_vat = parsed_data['vat_amount']
            
            # Check if VAT calculation is within 5% tolerance
            tolerance = Decimal('0.05')
            if abs(expected_vat - actual_vat) > (actual_vat * tolerance):
                self.log_warning(f"VAT calculation mismatch: expected {expected_vat}, got {actual_vat}")
                parsed_data['vat_validation_warning'] = True
        
        # Validate total calculation
        if (parsed_data['subtotal_amount'] and parsed_data['vat_amount'] and 
            parsed_data['total_amount']):
            expected_total = parsed_data['subtotal_amount'] + parsed_data['vat_amount']
            actual_total = parsed_data['total_amount']
            
            # Check if total calculation is within 5% tolerance
            tolerance = Decimal('0.05')
            if abs(expected_total - actual_total) > (actual_total * tolerance):
                self.log_warning(f"Total calculation mismatch: expected {expected_total}, got {actual_total}")
                parsed_data['total_validation_warning'] = True
        
        return parsed_data
    
    def _assess_parsing_quality(self, parsed_data: Dict[str, Any]) -> str:
        """Assess the quality of parsed data."""
        confidence = parsed_data.get('parsing_confidence', 0.0)
        
        if confidence >= 0.8:
            return 'HIGH'
        elif confidence >= 0.6:
            return 'MEDIUM'
        elif confidence >= 0.4:
            return 'LOW'
        else:
            return 'VERY_LOW'
    
    def _generate_extraction_notes(self, parsed_data: Dict[str, Any], text: str) -> List[str]:
        """Generate notes about the extraction process."""
        notes = []
        
        # Check for missing critical fields
        missing_fields = []
        if not parsed_data['invoice_number']:
            missing_fields.append('invoice number')
        if not parsed_data['total_amount']:
            missing_fields.append('total amount')
        if not parsed_data['country']:
            missing_fields.append('country')
        
        if missing_fields:
            notes.append(f"Missing critical fields: {', '.join(missing_fields)}")
        
        # Check for validation warnings
        if parsed_data.get('vat_validation_warning'):
            notes.append("VAT calculation validation failed - manual review recommended")
        if parsed_data.get('total_validation_warning'):
            notes.append("Total amount calculation validation failed - manual review recommended")
        
        # Add confidence information
        confidence = parsed_data.get('parsing_confidence', 0.0)
        notes.append(f"Parsing confidence: {confidence:.1%}")
        
        return notes
    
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