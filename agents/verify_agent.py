from datetime import datetime, date
from decimal import Decimal, InvalidOperation
from typing import Dict, Any, List, Optional
import re

from .base_agent import BaseAgent


class VerifyAgent(BaseAgent):
    """Agent responsible for verifying and validating extracted receipt data."""
    
    def __init__(self):
        super().__init__("VerifyAgent")
        
    async def process(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify the extracted receipt data for accuracy and completeness."""
        try:
            extracted_data = data.get('extracted_data', {})
            if not extracted_data:
                self.log_warning("No extracted data to verify - creating empty verification result")
                return self._create_empty_verification_result(data)
            
            self.log_info("Starting receipt verification")
            
            verification_results = {
                'date_validation': self._verify_date(extracted_data.get('date')),
                'amount_validation': self._verify_amounts(extracted_data),
                'vendor_validation': self._verify_vendor(extracted_data.get('vendor_name')),
                'items_validation': self._verify_items(extracted_data.get('items', [])),
                'mathematical_validation': self._verify_mathematics(extracted_data),
                'completeness_check': self._check_completeness(extracted_data)
            }
            
            # Calculate overall verification score
            verification_results['overall_score'] = self._calculate_verification_score(
                verification_results
            )
            
            # Generate recommendations
            verification_results['recommendations'] = self._generate_recommendations(
                verification_results
            )
            
            result = {
                'original_data': data,
                'verification_results': verification_results,
                'processing_status': 'success'
            }
            
            self.log_info(f"Verification completed with score: {verification_results['overall_score']}")
            return result
            
        except Exception as e:
            self.log_error("Failed to verify receipt", e)
            return {
                'original_data': data,
                'error': str(e),
                'processing_status': 'failed'
            }
    
    def _create_empty_verification_result(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create an empty verification result when no data is available."""
        verification_results = {
            'date_validation': {
                'valid': False,
                'issues': ['No data available for verification'],
                'confidence': 0.0
            },
            'amount_validation': {
                'valid': False,
                'issues': ['No amounts to verify'],
                'confidence': 0.0
            },
            'vendor_validation': {
                'valid': False,
                'issues': ['No vendor information available'],
                'confidence': 0.0
            },
            'items_validation': {
                'valid': False,
                'issues': ['No items to verify'],
                'confidence': 0.0
            },
            'mathematical_validation': {
                'valid': False,
                'issues': ['No mathematical calculations to verify'],
                'confidence': 0.0
            },
            'completeness_check': {
                'complete': False,
                'missing_fields': ['all fields'],
                'completeness_score': 0.0
            },
            'overall_score': 0.0,
            'recommendations': [
                'No data was extracted for verification',
                'Document may be empty or unreadable',
                'Manual review required',
                'Consider rescanning with better quality'
            ]
        }
        
        result = {
            'original_data': data,
            'verification_results': verification_results,
            'processing_status': 'success'
        }
        
        self.log_info("Created empty verification result")
        return result
    
    def _verify_date(self, date_str: str) -> Dict[str, Any]:
        """Verify date validity and reasonableness."""
        if not date_str:
            return {
                'valid': False,
                'issues': ['Date is missing'],
                'confidence': 0.0
            }
        
        try:
            # Try to parse the date
            parsed_date = self._parse_date(date_str)
            if not parsed_date:
                return {
                    'valid': False,
                    'issues': ['Date format is invalid'],
                    'confidence': 0.0
                }
            
            # Check if date is reasonable (not in future, not too old)
            today = date.today()
            if parsed_date > today:
                return {
                    'valid': False,
                    'issues': ['Date is in the future'],
                    'confidence': 0.0
                }
            
            # Check if date is not too old (within last 5 years)
            five_years_ago = date(today.year - 5, today.month, today.day)
            if parsed_date < five_years_ago:
                return {
                    'valid': False,
                    'issues': ['Date is too old (more than 5 years)'],
                    'confidence': 0.5
                }
            
            return {
                'valid': True,
                'parsed_date': parsed_date.isoformat(),
                'confidence': 1.0
            }
            
        except Exception as e:
            return {
                'valid': False,
                'issues': [f'Date parsing error: {str(e)}'],
                'confidence': 0.0
            }
    
    def _parse_date(self, date_str: str) -> Optional[date]:
        """Parse date string into date object."""
        # Remove any extra whitespace
        date_str = date_str.strip()
        
        # Try different date formats
        date_formats = [
            '%m/%d/%Y', '%m/%d/%y',
            '%Y/%m/%d', '%y/%m/%d',
            '%m-%d-%Y', '%m-%d-%y',
            '%Y-%m-%d', '%y-%m-%d',
            '%b %d, %Y', '%B %d, %Y',
            '%b %d %Y', '%B %d %Y'
        ]
        
        for fmt in date_formats:
            try:
                return datetime.strptime(date_str, fmt).date()
            except ValueError:
                continue
        
        return None
    
    def _verify_amounts(self, receipt_data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify amount validity and consistency."""
        issues = []
        confidence = 1.0
        
        total_amount = receipt_data.get('total_amount')
        tax_amount = receipt_data.get('tax_amount')
        subtotal = receipt_data.get('subtotal')
        
        # Check if total amount is valid
        if not total_amount:
            issues.append('Total amount is missing')
            confidence -= 0.3
        elif total_amount <= 0:
            issues.append('Total amount must be positive')
            confidence -= 0.5
        
        # Check if tax amount is reasonable (typically 0-15%)
        if tax_amount is not None and total_amount:
            tax_percentage = (tax_amount / total_amount) * 100
            if tax_percentage > 15:
                issues.append(f'Tax percentage seems high: {tax_percentage:.1f}%')
                confidence -= 0.2
            elif tax_percentage < 0:
                issues.append('Tax amount is negative')
                confidence -= 0.5
        
        # Check mathematical consistency
        if all([subtotal, tax_amount, total_amount]):
            calculated_total = subtotal + tax_amount
            if abs(calculated_total - total_amount) > Decimal('0.01'):
                issues.append('Total amount does not match subtotal + tax')
                confidence -= 0.4
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'confidence': max(0.0, confidence)
        }
    
    def _verify_vendor(self, vendor_name: str) -> Dict[str, Any]:
        """Verify vendor name validity."""
        if not vendor_name or vendor_name == "Unknown Vendor":
            return {
                'valid': False,
                'issues': ['Vendor name is missing or unknown'],
                'confidence': 0.0
            }
        
        # Check for reasonable vendor name length
        if len(vendor_name) < 2:
            return {
                'valid': False,
                'issues': ['Vendor name is too short'],
                'confidence': 0.3
            }
        
        if len(vendor_name) > 100:
            return {
                'valid': False,
                'issues': ['Vendor name is too long'],
                'confidence': 0.5
            }
        
        # Check for common receipt words that shouldn't be vendor names
        receipt_words = ['RECEIPT', 'TOTAL', 'SUBTOTAL', 'TAX', 'AMOUNT', 'DUE']
        if any(word in vendor_name.upper() for word in receipt_words):
            return {
                'valid': False,
                'issues': ['Vendor name contains receipt keywords'],
                'confidence': 0.2
            }
        
        return {
            'valid': True,
            'confidence': 1.0
        }
    
    def _verify_items(self, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Verify individual items in the receipt."""
        if not items:
            return {
                'valid': False,
                'issues': ['No items found in receipt'],
                'confidence': 0.0
            }
        
        issues = []
        valid_items = 0
        
        for i, item in enumerate(items):
            item_issues = []
            
            # Check item description
            description = item.get('description', '')
            if not description or len(description.strip()) < 1:
                item_issues.append('Item description is missing')
            
            # Check item price
            price = item.get('price')
            if price is None:
                item_issues.append('Item price is missing')
            elif price <= 0:
                item_issues.append('Item price must be positive')
            
            if not item_issues:
                valid_items += 1
            else:
                issues.append(f"Item {i+1}: {', '.join(item_issues)}")
        
        confidence = valid_items / len(items) if items else 0.0
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'confidence': confidence,
            'valid_items_count': valid_items,
            'total_items_count': len(items)
        }
    
    def _verify_mathematics(self, receipt_data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify mathematical consistency of receipt amounts."""
        issues = []
        confidence = 1.0
        
        total_amount = receipt_data.get('total_amount')
        items = receipt_data.get('items', [])
        
        if total_amount and items:
            # Calculate total from items
            items_total = sum(item.get('price', 0) for item in items)
            
            # Check if items total matches receipt total (within reasonable tolerance)
            if abs(items_total - total_amount) > Decimal('0.50'):
                issues.append(f'Items total (${items_total}) does not match receipt total (${total_amount})')
                confidence -= 0.4
        
        return {
            'valid': len(issues) == 0,
            'issues': issues,
            'confidence': max(0.0, confidence)
        }
    
    def _check_completeness(self, receipt_data: Dict[str, Any]) -> Dict[str, Any]:
        """Check completeness of extracted data."""
        required_fields = ['vendor_name', 'total_amount']
        optional_fields = ['date', 'tax_amount', 'subtotal', 'receipt_number', 'payment_method']
        
        missing_required = [field for field in required_fields 
                          if not receipt_data.get(field)]
        missing_optional = [field for field in optional_fields 
                          if not receipt_data.get(field)]
        
        completeness_score = 1.0 - (len(missing_required) * 0.3) - (len(missing_optional) * 0.1)
        completeness_score = max(0.0, completeness_score)
        
        issues = []
        if missing_required:
            issues.append(f'Missing required fields: {", ".join(missing_required)}')
        if missing_optional:
            issues.append(f'Missing optional fields: {", ".join(missing_optional)}')
        
        return {
            'complete': len(missing_required) == 0,
            'completeness_score': completeness_score,
            'issues': issues,
            'missing_required': missing_required,
            'missing_optional': missing_optional
        }
    
    def _calculate_verification_score(self, verification_results: Dict[str, Any]) -> float:
        """Calculate overall verification score."""
        scores = []
        
        # Weight different verification aspects
        weights = {
            'date_validation': 0.15,
            'amount_validation': 0.25,
            'vendor_validation': 0.15,
            'items_validation': 0.20,
            'mathematical_validation': 0.15,
            'completeness_check': 0.10
        }
        
        for key, weight in weights.items():
            if key in verification_results:
                result = verification_results[key]
                if 'confidence' in result:
                    scores.append(result['confidence'] * weight)
                elif 'completeness_score' in result:
                    scores.append(result['completeness_score'] * weight)
        
        return sum(scores) if scores else 0.0
    
    def _generate_recommendations(self, verification_results: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on verification results."""
        recommendations = []
        
        # Date recommendations
        date_result = verification_results.get('date_validation', {})
        if not date_result.get('valid', True):
            recommendations.append("Review and correct the receipt date")
        
        # Amount recommendations
        amount_result = verification_results.get('amount_validation', {})
        if not amount_result.get('valid', True):
            recommendations.append("Verify receipt amounts for accuracy")
        
        # Vendor recommendations
        vendor_result = verification_results.get('vendor_validation', {})
        if not vendor_result.get('valid', True):
            recommendations.append("Confirm vendor name extraction")
        
        # Items recommendations
        items_result = verification_results.get('items_validation', {})
        if not items_result.get('valid', True):
            recommendations.append("Review individual item details")
        
        # Completeness recommendations
        completeness_result = verification_results.get('completeness_check', {})
        if not completeness_result.get('complete', True):
            recommendations.append("Consider manual review for missing data")
        
        # Overall score recommendations
        overall_score = verification_results.get('overall_score', 0.0)
        if overall_score < 0.5:
            recommendations.append("Receipt may require manual processing")
        elif overall_score < 0.8:
            recommendations.append("Consider manual verification of key fields")
        
        return recommendations 