"""
Ollama Integration for Enhanced Agent Capabilities
"""

import asyncio
import logging
from typing import Dict, Any, Optional, List
import json

try:
    import ollama
except ImportError:
    print("Warning: Ollama not found. Please install ollama package.")
    ollama = None


class OllamaIntegration:
    """Integration with Ollama for enhanced agent capabilities."""
    
    def __init__(self, model: str = "llama2", host: str = "http://localhost:11434"):
        self.logger = logging.getLogger("ollama_integration")
        self.model = model
        self.host = host
        
        if ollama is None:
            raise ImportError("Ollama package is required for enhanced capabilities")
        
        try:
            self.client = ollama.Client(host=host)
            self.logger.info(f"Ollama client initialized with model: {model}")
        except Exception as e:
            self.logger.error(f"Failed to initialize Ollama client: {str(e)}")
            raise
    
    async def enhance_text_extraction(self, extracted_text: str, confidence_score: float) -> Dict[str, Any]:
        """Use Ollama to enhance text extraction and improve confidence."""
        try:
            prompt = f"""
            Analyze the following OCR-extracted text from a receipt and improve its quality:
            
            Original Text: {extracted_text}
            Confidence Score: {confidence_score}
            
            Please:
            1. Correct any obvious OCR errors
            2. Identify missing or unclear information
            3. Suggest improvements for better extraction
            4. Provide a confidence assessment
            
            Return your analysis as JSON with the following structure:
            {{
                "corrected_text": "improved text",
                "missing_info": ["list of missing information"],
                "suggestions": ["list of improvement suggestions"],
                "confidence_assessment": "HIGH/MEDIUM/LOW",
                "reasoning": "explanation of your assessment"
            }}
            """
            
            response = await self._call_ollama(prompt)
            return self._parse_ollama_response(response)
            
        except Exception as e:
            self.logger.error(f"Text enhancement failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'original_text': extracted_text
            }
    
    async def validate_extracted_data(self, extracted_data: Dict[str, Any]) -> Dict[str, Any]:
        """Use Ollama to validate and enhance extracted receipt data."""
        try:
            prompt = f"""
            Validate the following extracted receipt data for accuracy and completeness:
            
            Extracted Data: {json.dumps(extracted_data, indent=2)}
            
            Please analyze:
            1. Data completeness and accuracy
            2. Logical consistency (e.g., totals, dates)
            3. Missing critical information
            4. Potential errors or anomalies
            
            Return your validation as JSON with the following structure:
            {{
                "validation_score": 0.0-1.0,
                "completeness_score": 0.0-1.0,
                "accuracy_score": 0.0-1.0,
                "issues": ["list of identified issues"],
                "suggestions": ["list of improvement suggestions"],
                "confidence": "HIGH/MEDIUM/LOW",
                "recommendations": "specific recommendations for improvement"
            }}
            """
            
            response = await self._call_ollama(prompt)
            return self._parse_ollama_response(response)
            
        except Exception as e:
            self.logger.error(f"Data validation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'original_data': extracted_data
            }
    
    async def generate_insights(self, processing_results: Dict[str, Any]) -> Dict[str, Any]:
        """Use Ollama to generate insights and recommendations from processing results."""
        try:
            prompt = f"""
            Analyze the following receipt processing results and generate insights:
            
            Processing Results: {json.dumps(processing_results, indent=2)}
            
            Please provide:
            1. Key insights about the receipt data
            2. Spending patterns and trends
            3. Data quality assessment
            4. Recommendations for improvement
            5. Business intelligence insights
            
            Return your analysis as JSON with the following structure:
            {{
                "key_insights": ["list of key insights"],
                "spending_patterns": "analysis of spending patterns",
                "data_quality": "assessment of data quality",
                "recommendations": ["list of recommendations"],
                "business_intelligence": "business intelligence insights",
                "risk_factors": ["identified risk factors"],
                "opportunities": ["identified opportunities"]
            }}
            """
            
            response = await self._call_ollama(prompt)
            return self._parse_ollama_response(response)
            
        except Exception as e:
            self.logger.error(f"Insight generation failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'original_results': processing_results
            }
    
    async def enhance_report_generation(self, report_data: Dict[str, Any]) -> Dict[str, Any]:
        """Use Ollama to enhance report generation with better analysis and recommendations."""
        try:
            prompt = f"""
            Enhance the following report data with better analysis and recommendations:
            
            Report Data: {json.dumps(report_data, indent=2)}
            
            Please enhance:
            1. Executive summary with key findings
            2. Detailed analysis with actionable insights
            3. Strategic recommendations
            4. Risk assessment and mitigation strategies
            5. Future trends and predictions
            
            Return your enhanced report as JSON with the following structure:
            {{
                "executive_summary": "enhanced executive summary",
                "detailed_analysis": "comprehensive analysis",
                "strategic_recommendations": ["list of strategic recommendations"],
                "risk_assessment": "risk analysis and mitigation",
                "future_trends": "predictions and trends",
                "action_items": ["specific action items"],
                "success_metrics": ["key success metrics"]
            }}
            """
            
            response = await self._call_ollama(prompt)
            return self._parse_ollama_response(response)
            
        except Exception as e:
            self.logger.error(f"Report enhancement failed: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'original_report': report_data
            }
    
    async def _call_ollama(self, prompt: str) -> str:
        """Make a call to Ollama with the given prompt."""
        try:
            response = self.client.chat(
                model=self.model,
                messages=[{
                    'role': 'user',
                    'content': prompt
                }]
            )
            return response['message']['content']
        except Exception as e:
            self.logger.error(f"Ollama API call failed: {str(e)}")
            raise
    
    def _parse_ollama_response(self, response: str) -> Dict[str, Any]:
        """Parse Ollama response and extract JSON if present."""
        try:
            # Try to extract JSON from the response
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            
            if start_idx != -1 and end_idx != 0:
                json_str = response[start_idx:end_idx]
                return json.loads(json_str)
            else:
                # If no JSON found, return the raw response
                return {
                    'success': True,
                    'raw_response': response,
                    'parsed': False
                }
        except json.JSONDecodeError as e:
            self.logger.warning(f"Failed to parse JSON from Ollama response: {str(e)}")
            return {
                'success': True,
                'raw_response': response,
                'parsed': False,
                'parse_error': str(e)
            }
    
    async def test_connection(self) -> Dict[str, Any]:
        """Test the connection to Ollama."""
        try:
            # Try to list available models
            models = self.client.list()
            return {
                'success': True,
                'available_models': [model['name'] for model in models['models']],
                'current_model': self.model,
                'host': self.host
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'host': self.host
            }
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the current model."""
        return {
            'model': self.model,
            'host': self.host,
            'available': ollama is not None
        } 