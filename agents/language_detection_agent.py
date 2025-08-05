#!/usr/bin/env python3
"""
Language Detection Agent for OCR Receipt Processing
"""

import logging
import re
from typing import Dict, Any, List
from agents.base_agent import BaseAgent


class LanguageDetectionAgent(BaseAgent):
    """Agent for detecting the language of extracted text."""
    
    def __init__(self):
        super().__init__("LanguageDetectionAgent")
        self.logger = logging.getLogger(__name__)
        
        # Language patterns and keywords for detection
        self.language_patterns = {
            'english': {
                'keywords': ['total', 'amount', 'receipt', 'date', 'time', 'tax', 'subtotal', 'change', 'cash', 'card'],
                'patterns': [r'\b(?:total|amount|receipt|date|time|tax|subtotal|change|cash|card)\b']
            },
            'german': {
                'keywords': ['gesamt', 'betrag', 'quittung', 'datum', 'uhrzeit', 'steuer', 'zwischensumme', 'wechselgeld', 'bargeld', 'karte'],
                'patterns': [r'\b(?:gesamt|betrag|quittung|datum|uhrzeit|steuer|zwischensumme|wechselgeld|bargeld|karte)\b']
            },
            'french': {
                'keywords': ['total', 'montant', 'reçu', 'date', 'heure', 'taxe', 'sous-total', 'monnaie', 'espèces', 'carte'],
                'patterns': [r'\b(?:total|montant|reçu|date|heure|taxe|sous-total|monnaie|espèces|carte)\b']
            },
            'italian': {
                'keywords': ['totale', 'importo', 'ricevuta', 'data', 'ora', 'tassa', 'subtotale', 'resto', 'contanti', 'carta'],
                'patterns': [r'\b(?:totale|importo|ricevuta|data|ora|tassa|subtotale|resto|contanti|carta)\b']
            },
            'portuguese': {
                'keywords': ['total', 'valor', 'recibo', 'data', 'hora', 'imposto', 'subtotal', 'troco', 'dinheiro', 'cartão'],
                'patterns': [r'\b(?:total|valor|recibo|data|hora|imposto|subtotal|troco|dinheiro|cartão)\b']
            },
            'hindi': {
                'keywords': ['कुल', 'राशि', 'रसीद', 'तारीख', 'समय', 'कर', 'उप-कुल', 'बदला', 'नकद', 'कार्ड'],
                'patterns': [r'\b(?:कुल|राशि|रसीद|तारीख|समय|कर|उप-कुल|बदला|नकद|कार्ड)\b']
            },
            'spanish': {
                'keywords': ['total', 'monto', 'recibo', 'fecha', 'hora', 'impuesto', 'subtotal', 'cambio', 'efectivo', 'tarjeta'],
                'patterns': [r'\b(?:total|monto|recibo|fecha|hora|impuesto|subtotal|cambio|efectivo|tarjeta)\b']
            }
        }
    
    async def process(self, input_data: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Detect the language of extracted text."""
        self.logger.info("Starting language detection")
        
        try:
            # Extract text from input data
            extracted_text = input_data.get('extracted_text', '')
            if not extracted_text:
                return {
                    'status': 'error',
                    'error': 'No extracted text provided for language detection',
                    'detected_language': 'unknown',
                    'confidence': 0.0
                }
            
            # Detect language
            detected_language, confidence = self._detect_language(extracted_text)
            
            self.logger.info(f"Detected language: {detected_language} with confidence: {confidence}")
            
            return {
                'status': 'success',
                'detected_language': detected_language,
                'confidence': confidence,
                'supported_languages': list(self.language_patterns.keys()),
                'text_sample': extracted_text[:200] + '...' if len(extracted_text) > 200 else extracted_text,
                'language_detection_result': {
                    'detected_language': detected_language,
                    'confidence': confidence,
                    'needs_translation': detected_language != 'english'
                }
            }
            
        except Exception as e:
            self.logger.error(f"Error in language detection: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'detected_language': 'unknown',
                'confidence': 0.0
            }
    
    def _detect_language(self, text: str) -> tuple[str, float]:
        """Detect the language of the given text."""
        if not text:
            return 'unknown', 0.0
        
        # Convert text to lowercase for better matching
        text_lower = text.lower()
        
        # Score each language based on keyword matches
        language_scores = {}
        
        for language, patterns in self.language_patterns.items():
            score = 0
            total_keywords = len(patterns['keywords'])
            
            # Check for keyword matches
            for keyword in patterns['keywords']:
                if keyword.lower() in text_lower:
                    score += 1
            
            # Check for pattern matches
            for pattern in patterns['patterns']:
                if re.search(pattern, text_lower, re.IGNORECASE):
                    score += 0.5
            
            # Calculate confidence as percentage
            confidence = (score / total_keywords) * 100 if total_keywords > 0 else 0
            language_scores[language] = confidence
        
        # Find the language with highest confidence
        if language_scores:
            best_language = max(language_scores, key=language_scores.get)
            best_confidence = language_scores[best_language]
            
            # If confidence is too low, default to English
            if best_confidence < 20:
                return 'english', 50.0
            
            return best_language, best_confidence
        
        # Default to English if no patterns match
        return 'english', 50.0
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages."""
        return list(self.language_patterns.keys()) 