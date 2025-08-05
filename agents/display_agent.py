#!/usr/bin/env python3
"""
Display Agent for OCR Receipt Processing
"""

import logging
import json
from datetime import datetime
from typing import Dict, Any, Optional
from agents.base_agent import BaseAgent


class DisplayAgent(BaseAgent):
    """Agent for displaying receipt information in a user-friendly format."""

    def __init__(self):
        super().__init__("DisplayAgent")
        self.logger = logging.getLogger(__name__)

        # Display templates for different languages
        self.display_templates = {
            'english': {
                'title': 'Receipt Details',
                'merchant': 'Merchant',
                'date': 'Date',
                'time': 'Time',
                'total': 'Total Amount',
                'subtotal': 'Subtotal',
                'tax': 'Tax',
                'items': 'Items',
                'payment_method': 'Payment Method',
                'receipt_number': 'Receipt Number',
                'currency': 'Currency',
                'language_info': 'Original Language',
                'translation_info': 'Translation Status'
            },
            'german': {
                'title': 'Quittungsdetails',
                'merchant': 'Händler',
                'date': 'Datum',
                'time': 'Zeit',
                'total': 'Gesamtbetrag',
                'subtotal': 'Zwischensumme',
                'tax': 'Steuer',
                'items': 'Artikel',
                'payment_method': 'Zahlungsmethode',
                'receipt_number': 'Quittungsnummer',
                'currency': 'Währung',
                'language_info': 'Ursprüngliche Sprache',
                'translation_info': 'Übersetzungsstatus'
            },
            'french': {
                'title': 'Détails du Reçu',
                'merchant': 'Commerçant',
                'date': 'Date',
                'time': 'Heure',
                'total': 'Montant Total',
                'subtotal': 'Sous-total',
                'tax': 'Taxe',
                'items': 'Articles',
                'payment_method': 'Méthode de Paiement',
                'receipt_number': 'Numéro de Reçu',
                'currency': 'Devise',
                'language_info': 'Langue d\'Origine',
                'translation_info': 'Statut de Traduction'
            },
            'italian': {
                'title': 'Dettagli Ricevuta',
                'merchant': 'Commerciante',
                'date': 'Data',
                'time': 'Ora',
                'total': 'Importo Totale',
                'subtotal': 'Subtotale',
                'tax': 'Tassa',
                'items': 'Articoli',
                'payment_method': 'Metodo di Pagamento',
                'receipt_number': 'Numero Ricevuta',
                'currency': 'Valuta',
                'language_info': 'Lingua Originale',
                'translation_info': 'Stato Traduzione'
            },
            'portuguese': {
                'title': 'Detalhes do Recibo',
                'merchant': 'Comerciante',
                'date': 'Data',
                'time': 'Hora',
                'total': 'Valor Total',
                'subtotal': 'Subtotal',
                'tax': 'Imposto',
                'items': 'Itens',
                'payment_method': 'Método de Pagamento',
                'receipt_number': 'Número do Recibo',
                'currency': 'Moeda',
                'language_info': 'Idioma Original',
                'translation_info': 'Status da Tradução'
            },
            'hindi': {
                'title': 'रसीद विवरण',
                'merchant': 'व्यापारी',
                'date': 'तारीख',
                'time': 'समय',
                'total': 'कुल राशि',
                'subtotal': 'उप-कुल',
                'tax': 'कर',
                'items': 'वस्तुएं',
                'payment_method': 'भुगतान विधि',
                'receipt_number': 'रसीद संख्या',
                'currency': 'मुद्रा',
                'language_info': 'मूल भाषा',
                'translation_info': 'अनुवाद स्थिति'
            },
            'spanish': {
                'title': 'Detalles del Recibo',
                'merchant': 'Comerciante',
                'date': 'Fecha',
                'time': 'Hora',
                'total': 'Monto Total',
                'subtotal': 'Subtotal',
                'tax': 'Impuesto',
                'items': 'Artículos',
                'payment_method': 'Método de Pago',
                'receipt_number': 'Número de Recibo',
                'currency': 'Moneda',
                'language_info': 'Idioma Original',
                'translation_info': 'Estado de Traducción'
            }
        }

    async def process(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Process and display receipt information."""
        self.logger.info("Starting display agent processing")
        
        try:
            # Extract data from input
            analysis_result = input_data.get('analysis_result', {})
            translation_result = input_data.get('translation_result', {})
            language_detection_result = input_data.get('language_detection_result', {})
            
            # Determine display language (default to English)
            original_language = language_detection_result.get('detected_language', 'english')
            display_language = 'english'  # Always display in English for consistency
            
            # Get display template
            template = self.display_templates.get(display_language, self.display_templates['english'])
            
            # Format receipt data
            formatted_receipt = self._format_receipt_data(
                analysis_result, 
                translation_result, 
                language_detection_result, 
                template
            )
            
            # Create display output
            display_output = {
                'title': template['title'],
                'receipt_data': formatted_receipt,
                'display_language': display_language,
                'original_language': original_language,
                'translation_used': bool(translation_result.get('translated_text')),
                'processing_timestamp': datetime.now().isoformat()
            }
            
            self.logger.info(f"Display agent completed successfully. Original language: {original_language}")
            
            return {
                'status': 'completed',
                'processing_status': 'success',
                'output_data': display_output,
                'message': f"Receipt displayed successfully in {display_language}"
            }
            
        except Exception as e:
            self.logger.error(f"Error in display agent: {str(e)}")
            return {
                'status': 'error',
                'processing_status': 'failed',
                'error': str(e),
                'message': 'Failed to display receipt information'
            }

    def _format_receipt_data(self, analysis_result: Dict[str, Any], 
                           translation_result: Dict[str, Any], 
                           language_detection_result: Dict[str, Any], 
                           template: Dict[str, str]) -> Dict[str, Any]:
        """Format receipt data for display."""
        
        # Extract basic receipt information
        receipt_data = analysis_result.get('extracted_data', {})
        
        # Format the receipt information
        formatted_data = {
            'merchant': {
                'label': template['merchant'],
                'value': receipt_data.get('merchant_name', 'Unknown'),
                'confidence': receipt_data.get('merchant_confidence', 0.0)
            },
            'date': {
                'label': template['date'],
                'value': receipt_data.get('date', 'Unknown'),
                'confidence': receipt_data.get('date_confidence', 0.0)
            },
            'time': {
                'label': template['time'],
                'value': receipt_data.get('time', 'Unknown'),
                'confidence': receipt_data.get('time_confidence', 0.0)
            },
            'total': {
                'label': template['total'],
                'value': receipt_data.get('total_amount', 'Unknown'),
                'currency': receipt_data.get('currency', 'USD'),
                'confidence': receipt_data.get('total_confidence', 0.0)
            },
            'subtotal': {
                'label': template['subtotal'],
                'value': receipt_data.get('subtotal', 'Unknown'),
                'confidence': receipt_data.get('subtotal_confidence', 0.0)
            },
            'tax': {
                'label': template['tax'],
                'value': receipt_data.get('tax_amount', 'Unknown'),
                'confidence': receipt_data.get('tax_confidence', 0.0)
            },
            'items': {
                'label': template['items'],
                'value': receipt_data.get('items', []),
                'count': len(receipt_data.get('items', []))
            },
            'payment_method': {
                'label': template['payment_method'],
                'value': receipt_data.get('payment_method', 'Unknown'),
                'confidence': receipt_data.get('payment_method_confidence', 0.0)
            },
            'receipt_number': {
                'label': template['receipt_number'],
                'value': receipt_data.get('receipt_number', 'Unknown'),
                'confidence': receipt_data.get('receipt_number_confidence', 0.0)
            },
            'language_info': {
                'label': template['language_info'],
                'value': language_detection_result.get('detected_language', 'Unknown'),
                'confidence': language_detection_result.get('confidence', 0.0)
            },
            'translation_info': {
                'label': template['translation_info'],
                'value': 'Translated' if translation_result.get('translated_text') else 'Not Required',
                'original_text': translation_result.get('original_text', ''),
                'translated_text': translation_result.get('translated_text', '')
            }
        }
        
        return formatted_data

    def get_supported_languages(self) -> list:
        """Get list of supported display languages."""
        return list(self.display_templates.keys())

    def get_display_template(self, language: str) -> Dict[str, str]:
        """Get display template for a specific language."""
        return self.display_templates.get(language, self.display_templates['english']) 