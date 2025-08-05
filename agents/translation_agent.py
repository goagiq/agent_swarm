#!/usr/bin/env python3
"""
Translation Agent for OCR Receipt Processing
"""

import logging
import json
import asyncio
from typing import Dict, Any, Optional
from agents.base_agent import BaseAgent


class TranslationAgent(BaseAgent):
    """Agent for translating text from various languages to English using Ollama."""
    
    def __init__(self, ollama_host: str = "http://localhost:11434", ollama_model: str = "llama3.2:latest"):
        super().__init__("TranslationAgent")
        self.logger = logging.getLogger(__name__)
        self.ollama_host = ollama_host
        self.ollama_model = ollama_model
        
        # Supported languages for translation
        self.supported_languages = {
            'german': 'German',
            'french': 'French', 
            'italian': 'Italian',
            'portuguese': 'Portuguese',
            'hindi': 'Hindi',
            'spanish': 'Spanish'
        }
    
    async def process(self, input_data: Dict[str, Any], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Translate text from detected language to English."""
        self.logger.info("Starting translation process")
        
        try:
            # Extract data from input
            extracted_text = input_data.get('extracted_text', '')
            detected_language = input_data.get('detected_language', 'unknown')
            
            if not extracted_text:
                return {
                    'status': 'error',
                    'error': 'No text provided for translation',
                    'translated_text': '',
                    'original_language': detected_language
                }
            
            # Check if translation is needed
            if detected_language == 'english' or detected_language == 'unknown':
                return {
                    'status': 'success',
                    'translated_text': extracted_text,
                    'original_language': detected_language,
                    'translation_needed': False,
                    'translation_result': {
                        'original_text': extracted_text,
                        'translated_text': extracted_text,
                        'source_language': detected_language,
                        'target_language': 'english',
                        'translation_quality': 'not_applicable'
                    }
                }
            
            # Check if language is supported
            if detected_language not in self.supported_languages:
                return {
                    'status': 'error',
                    'error': f'Language {detected_language} is not supported for translation',
                    'translated_text': extracted_text,
                    'original_language': detected_language,
                    'supported_languages': list(self.supported_languages.keys())
                }
            
            # Perform translation using Ollama
            translated_text = await self._translate_with_ollama(extracted_text, detected_language)
            
            if translated_text:
                self.logger.info(f"Successfully translated from {detected_language} to English")
                return {
                    'status': 'success',
                    'translated_text': translated_text,
                    'original_language': detected_language,
                    'translation_needed': True,
                    'translation_result': {
                        'original_text': extracted_text,
                        'translated_text': translated_text,
                        'source_language': detected_language,
                        'target_language': 'english',
                        'translation_quality': 'high'
                    }
                }
            else:
                return {
                    'status': 'error',
                    'error': 'Translation failed - no response from Ollama',
                    'translated_text': extracted_text,
                    'original_language': detected_language
                }
                
        except Exception as e:
            self.logger.error(f"Error in translation: {str(e)}")
            return {
                'status': 'error',
                'error': str(e),
                'translated_text': input_data.get('extracted_text', ''),
                'original_language': input_data.get('detected_language', 'unknown')
            }
    
    async def _translate_with_ollama(self, text: str, source_language: str) -> Optional[str]:
        """Translate text using Ollama API."""
        try:
            import aiohttp
            
            # Prepare the prompt for translation
            language_name = self.supported_languages.get(source_language, source_language)
            prompt = f"""Translate the following {language_name} text to English. 
            Only provide the English translation, no explanations or additional text.
            
            {language_name} text:
            {text}
            
            English translation:"""
            
            # Prepare the request payload
            payload = {
                "model": self.ollama_model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,  # Low temperature for consistent translation
                    "top_p": 0.9,
                    "max_tokens": 1000
                }
            }
            
            # Make request to Ollama
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.ollama_host}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=30)
                ) as response:
                    
                    if response.status == 200:
                        result = await response.json()
                        translated_text = result.get('response', '').strip()
                        
                        # Clean up the response
                        if translated_text:
                            # Remove any markdown formatting or extra text
                            translated_text = self._clean_translation_response(translated_text)
                            return translated_text
                    
                    self.logger.error(f"Ollama API error: {response.status}")
                    return None
                    
        except Exception as e:
            self.logger.error(f"Error calling Ollama API: {str(e)}")
            return None
    
    def _clean_translation_response(self, response: str) -> str:
        """Clean up the translation response from Ollama."""
        # Remove common prefixes/suffixes that might be added
        prefixes_to_remove = [
            "English translation:",
            "Translation:",
            "Here's the translation:",
            "The English translation is:"
        ]
        
        cleaned = response
        for prefix in prefixes_to_remove:
            if cleaned.lower().startswith(prefix.lower()):
                cleaned = cleaned[len(prefix):].strip()
        
        # Remove any markdown formatting
        cleaned = cleaned.replace('```', '').replace('**', '').replace('*', '')
        
        # Remove extra whitespace
        cleaned = ' '.join(cleaned.split())
        
        return cleaned
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get dictionary of supported languages."""
        return self.supported_languages.copy() 