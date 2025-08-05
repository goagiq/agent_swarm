"""
DP-Bench Integration Module

This module provides integration with the DP-Bench evaluation framework for testing
OCR and parsing quality. It wraps the dp-bench evaluation functions and provides
a simplified interface for the QualityAgent to use.

DP-Bench provides three key metrics:
- NID (Normalized Indel Distance) for element detection and serialization
- TEDS (Tree Edit Distance-based Similarity) for table structure and content
- TEDS-S (Tree Edit Distance-based Similarity-Struct) for table structure only
"""

import os
import sys
import json
import tempfile
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import logging

# Add dp-bench to path
dp_bench_path = Path(__file__).parent / "dp-bench"
if dp_bench_path.exists():
    sys.path.insert(0, str(dp_bench_path))
    sys.path.insert(0, str(dp_bench_path / "src"))
else:
    logging.warning("DP-Bench not found. Please clone the repository first.")

try:
    from src.utils import read_file, check_data_validity
    from src.layout_evaluation import evaluate_layout, calc_nid
    from src.table_evaluation import evaluate_table
    DP_BENCH_AVAILABLE = True
except ImportError as e:
    logging.warning(f"DP-Bench evaluation modules not available: {e}")
    DP_BENCH_AVAILABLE = False


class DPBenchIntegration:
    """Integration class for DP-Bench evaluation capabilities."""
    
    def __init__(self):
        self.available = DP_BENCH_AVAILABLE
        if not self.available:
            logging.warning("DP-Bench integration not available. Install dp-bench dependencies.")
            return
            
        self.logger = logging.getLogger(__name__)
        self.reference_data = None
        self._load_reference_data()
    
    def _load_reference_data(self):
        """Load the reference dataset from dp-bench."""
        if not self.available:
            return
            
        try:
            reference_path = dp_bench_path / "dataset" / "reference.json"
            self.logger.info(f"Looking for reference data at: {reference_path}")
            
            if reference_path.exists():
                self.reference_data = read_file(str(reference_path))
                self.logger.info(f"Loaded DP-Bench reference data with {len(self.reference_data)} documents")
                
                # Debug: Check the structure of the first document
                if self.reference_data:
                    first_key = list(self.reference_data.keys())[0]
                    first_doc = self.reference_data[first_key]
                    self.logger.info(f"First document key: {first_key}")
                    self.logger.info(f"First document has {len(first_doc.get('elements', []))} elements")
            else:
                self.logger.warning(f"DP-Bench reference data not found at {reference_path}")
                self.available = False
        except Exception as e:
            self.logger.error(f"Failed to load DP-Bench reference data: {e}")
            self.available = False
    
    def create_prediction_data(self, ocr_text: str, document_id: str = "test_document") -> Dict[str, Any]:
        """
        Create prediction data in DP-Bench format from OCR text.
        
        Args:
            ocr_text: The OCR extracted text
            document_id: Unique identifier for the document
            
        Returns:
            Dictionary in DP-Bench prediction format
        """
        if not self.available:
            return {}
            
        # Create a simple prediction structure
        # In a real implementation, this would use a proper document parser
        # to extract layout elements, but for now we'll create a basic structure
        
        elements = []
        
        # Split text into lines and create paragraph elements
        lines = ocr_text.strip().split('\n')
        y_position = 100  # Starting position
        
        for i, line in enumerate(lines):
            if line.strip():  # Skip empty lines
                element = {
                    "coordinates": [
                        {"x": 100, "y": y_position},
                        {"x": 500, "y": y_position},
                        {"x": 500, "y": y_position + 20},
                        {"x": 100, "y": y_position + 20}
                    ],
                    "category": "Paragraph",
                    "id": i,
                    "page": 1,
                    "content": {
                        "text": line.strip(),
                        "html": "",
                        "markdown": ""
                    }
                }
                elements.append(element)
                y_position += 30
        
        return {
            document_id: {
                "elements": elements
            }
        }
    
    def evaluate_ocr_quality(self, ocr_text: str, document_id: str = "test_document") -> Dict[str, Any]:
        """
        Evaluate OCR quality using DP-Bench metrics.
        
        Args:
            ocr_text: The OCR extracted text
            document_id: Unique identifier for the document
            
        Returns:
            Dictionary containing evaluation results
        """
        if not self.available:
            return {
                "available": False,
                "error": "DP-Bench not available"
            }
        
        if not self.reference_data:
            return {
                "available": False,
                "error": "DP-Bench reference data not loaded"
            }
        
        try:
            # Create prediction data
            pred_data = self.create_prediction_data(ocr_text, document_id)
            
            # Find a suitable reference document for comparison
            # For now, we'll use the first available document
            ref_document_id = list(self.reference_data.keys())[0]
            ref_data = {ref_document_id: self.reference_data[ref_document_id]}
            
            # Evaluate layout (NID score)
            nid_score = evaluate_layout(ref_data, pred_data)
            
            # Evaluate table structure (TEDS and TEDS-S scores)
            teds_score, teds_s_score = evaluate_table(ref_data, pred_data)
            
            return {
                "available": True,
                "nid_score": nid_score,
                "teds_score": teds_score,
                "teds_s_score": teds_s_score,
                "overall_score": (nid_score + teds_score + teds_s_score) / 3,
                "document_id": document_id,
                "reference_document": ref_document_id
            }
            
        except Exception as e:
            self.logger.error(f"DP-Bench evaluation failed: {e}")
            return {
                "available": False,
                "error": str(e)
            }
    
    def evaluate_parsing_quality(self, parsed_data: Dict[str, Any], 
                               original_text: str, 
                               document_id: str = "test_document") -> Dict[str, Any]:
        """
        Evaluate parsing quality using DP-Bench metrics.
        
        Args:
            parsed_data: The parsed structured data
            original_text: The original OCR text
            document_id: Unique identifier for the document
            
        Returns:
            Dictionary containing parsing evaluation results
        """
        if not self.available:
            return {
                "available": False,
                "error": "DP-Bench not available"
            }
        
        if not self.reference_data:
            return {
                "available": False,
                "error": "DP-Bench reference data not loaded"
            }
        
        try:
            # Create a structured representation of the parsed data
            # Convert parsed data back to a document-like structure
            structured_text = self._convert_parsed_data_to_text(parsed_data)
            
            # Create prediction data from structured text
            pred_data = self.create_prediction_data(structured_text, document_id)
            
            # Find a suitable reference document
            ref_document_id = list(self.reference_data.keys())[0]
            ref_data = {ref_document_id: self.reference_data[ref_document_id]}
            
            # Evaluate layout (NID score)
            nid_score = evaluate_layout(ref_data, pred_data)
            
            # Evaluate table structure (TEDS and TEDS-S scores)
            teds_score, teds_s_score = evaluate_table(ref_data, pred_data)
            
            # Additional parsing-specific metrics
            parsing_metrics = self._calculate_parsing_specific_metrics(parsed_data, original_text)
            
            return {
                "available": True,
                "nid_score": nid_score,
                "teds_score": teds_score,
                "teds_s_score": teds_s_score,
                "overall_score": (nid_score + teds_score + teds_s_score) / 3,
                "parsing_metrics": parsing_metrics,
                "document_id": document_id,
                "reference_document": ref_document_id
            }
            
        except Exception as e:
            self.logger.error(f"DP-Bench parsing evaluation failed: {e}")
            return {
                "available": False,
                "error": str(e)
            }
    
    def _convert_parsed_data_to_text(self, parsed_data: Dict[str, Any]) -> str:
        """Convert parsed data back to a structured text representation."""
        lines = []
        
        # Add structured fields
        if parsed_data.get('invoice_number'):
            lines.append(f"Invoice Number: {parsed_data['invoice_number']}")
        
        if parsed_data.get('country'):
            lines.append(f"Country: {parsed_data['country']}")
        
        if parsed_data.get('subtotal_amount'):
            lines.append(f"Subtotal: {parsed_data['subtotal_amount']}")
        
        if parsed_data.get('vat_id_number'):
            lines.append(f"VAT ID: {parsed_data['vat_id_number']}")
        
        if parsed_data.get('vat_percentage'):
            lines.append(f"VAT %: {parsed_data['vat_percentage']}")
        
        if parsed_data.get('vat_amount'):
            lines.append(f"VAT Amount: {parsed_data['vat_amount']}")
        
        if parsed_data.get('total_amount'):
            lines.append(f"Total: {parsed_data['total_amount']}")
        
        if parsed_data.get('address'):
            lines.append(f"Address: {parsed_data['address']}")
        
        return '\n'.join(lines)
    
    def _calculate_parsing_specific_metrics(self, parsed_data: Dict[str, Any], 
                                          original_text: str) -> Dict[str, Any]:
        """Calculate parsing-specific quality metrics."""
        metrics = {}
        
        # Field completeness
        required_fields = ['invoice_number', 'country', 'subtotal_amount', 
                          'vat_id_number', 'vat_percentage', 'vat_amount', 
                          'total_amount', 'address']
        
        extracted_fields = [field for field in required_fields if parsed_data.get(field)]
        completeness_score = len(extracted_fields) / len(required_fields)
        metrics['field_completeness'] = completeness_score
        metrics['extracted_fields'] = extracted_fields
        metrics['missing_fields'] = [field for field in required_fields if not parsed_data.get(field)]
        
        # Data consistency
        consistency_issues = []
        
        # Check for numeric consistency
        try:
            if parsed_data.get('subtotal_amount') and parsed_data.get('vat_amount') and parsed_data.get('total_amount'):
                subtotal = float(str(parsed_data['subtotal_amount']).replace(',', ''))
                vat = float(str(parsed_data['vat_amount']).replace(',', ''))
                total = float(str(parsed_data['total_amount']).replace(',', ''))
                
                calculated_total = subtotal + vat
                if abs(calculated_total - total) > 0.01:
                    consistency_issues.append(f"Total amount mismatch: {total} vs calculated {calculated_total}")
        except (ValueError, TypeError):
            consistency_issues.append("Non-numeric amounts detected")
        
        # Check VAT percentage
        try:
            if parsed_data.get('vat_percentage'):
                vat_pct = float(str(parsed_data['vat_percentage']).replace('%', ''))
                if vat_pct < 0 or vat_pct > 100:
                    consistency_issues.append(f"Invalid VAT percentage: {vat_pct}%")
        except (ValueError, TypeError):
            consistency_issues.append("Invalid VAT percentage format")
        
        metrics['consistency_issues'] = consistency_issues
        metrics['consistency_score'] = 1.0 - (len(consistency_issues) * 0.1)  # Deduct 0.1 per issue
        
        # Text coverage (how much of original text was successfully parsed)
        structured_text = self._convert_parsed_data_to_text(parsed_data)
        coverage_score = len(structured_text) / max(len(original_text), 1)
        metrics['text_coverage'] = min(coverage_score, 1.0)
        
        return metrics
    
    def get_available_metrics(self) -> List[str]:
        """Get list of available evaluation metrics."""
        if self.available:
            return ["NID", "TEDS", "TEDS-S", "Field Completeness", "Data Consistency", "Text Coverage"]
        else:
            return []
    
    def is_available(self) -> bool:
        """Check if DP-Bench integration is available."""
        return self.available 