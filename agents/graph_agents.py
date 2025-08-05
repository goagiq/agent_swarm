"""
Graph-compatible agents for the OCR receipt processing system.
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime

from .graph_agent import GraphAgent, NodeType
from .scan_agent import ScanAgent
from .analyze_agent import AnalyzeAgent
from .verify_agent import VerifyAgent
from .reporting_agent import ReportingAgent
from .language_detection_agent import LanguageDetectionAgent
from .translation_agent import TranslationAgent
from .display_agent import DisplayAgent
from .quality_agent import QualityAgent


class GraphScanAgent(GraphAgent):
    """Graph-compatible scan agent for OCR processing."""
    
    def __init__(self):
        super().__init__("graph_scan_agent", NodeType.SCAN)
        self.scan_agent = ScanAgent()
    
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process PDF scanning with OCR."""
        self.logger.info("Starting graph scan agent processing")
        
        pdf_path = data.get('pdf_path')
        if not pdf_path:
            raise ValueError("PDF path is required for scanning")
        
        # Use the existing scan agent
        result = await self.scan_agent.process({'pdf_path': pdf_path})
        
        # If result is an async generator, consume it
        if hasattr(result, '__aiter__'):
            last = None
            async for update in result:
                last = update
            result = last

        # Format result for graph
        return {
            'status': 'completed',
            'processing_status': result.get('processing_status', 'success'),
            'output_data': {
                'extracted_text': result.get('extracted_text', ''),
                'confidence_score': result.get('confidence_score', 0.0),
                'page_count': result.get('page_count', 0),
                'scan_result': result
            },
            'message': 'OCR scanning completed successfully'
        }
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['pdf_path']
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['extracted_text', 'confidence_score', 'page_count', 'scan_result']


class GraphAnalyzeAgent(GraphAgent):
    """Graph-compatible analyze agent for data extraction."""
    
    def __init__(self):
        super().__init__("graph_analyze_agent", NodeType.ANALYZE)
        self.analyze_agent = AnalyzeAgent()
    
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process text analysis and data extraction."""
        self.logger.info("Starting graph analyze agent processing")
        
        # Get scan result, translation result, and quality result from dependencies
        scan_result = data.get('scan_result')
        translation_result = data.get('translation_result')
        quality_result = data.get('quality_result')
        
        if not scan_result:
            raise ValueError("Scan result is required for analysis")
        
        # Use translated text if available, otherwise use original text
        if translation_result and translation_result.get('translated_text'):
            # Use translated text for analysis
            analysis_input = {
                'extracted_text': translation_result['translated_text'],
                'confidence_score': scan_result.get('confidence_score', 0.0),
                'original_text': scan_result.get('extracted_text', ''),
                'translation_info': {
                    'original_language': translation_result.get('original_language', 'unknown'),
                    'translation_needed': translation_result.get('translation_needed', False)
                }
            }
        else:
            # Use original text for analysis
            analysis_input = scan_result
        
        # Add quality information if available
        if quality_result:
            analysis_input['quality_metrics'] = quality_result.get('quality_metrics', {})
            analysis_input['quality_grade'] = quality_result.get('quality_grade', 'F')
            analysis_input['overall_quality_score'] = quality_result.get('overall_quality_score', 0.0)
        
        # Use the existing analyze agent
        result = await self.analyze_agent.process(analysis_input)
        
        # If result is an async generator, consume it
        if hasattr(result, '__aiter__'):
            last = None
            async for update in result:
                last = update
            result = last

        # Format result for graph
        return {
            'status': 'completed',
            'processing_status': result.get('processing_status', 'success'),
            'output_data': {
                'extracted_data': result.get('extracted_data', {}),
                'extraction_quality': result.get('extraction_quality', 'LOW'),
                'analyze_result': result
            },
            'message': 'Data extraction completed successfully'
        }
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['scan_result', 'translation_result', 'quality_result']
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['extracted_data', 'extraction_quality', 'analyze_result']


class GraphVerifyAgent(GraphAgent):
    """Graph-compatible verify agent for data validation."""
    
    def __init__(self):
        super().__init__("graph_verify_agent", NodeType.VERIFY)
        self.verify_agent = VerifyAgent()
    
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process data verification and validation."""
        self.logger.info("Starting graph verify agent processing")
        
        # Get analyze result from dependencies
        analyze_result = data.get('analyze_result')
        if not analyze_result:
            raise ValueError("Analysis result is required for verification")
        
        # Use the existing verify agent
        result = await self.verify_agent.process(analyze_result)
        
        # If result is an async generator, consume it
        if hasattr(result, '__aiter__'):
            last = None
            async for update in result:
                last = update
            result = last

        # Format result for graph
        return {
            'status': 'completed',
            'processing_status': result.get('processing_status', 'success'),
            'output_data': {
                'verification_results': result.get('verification_results', {}),
                'overall_score': result.get('verification_results', {}).get('overall_score', 0.0),
                'verify_result': result
            },
            'message': 'Data verification completed successfully'
        }
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['analyze_result']
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['verification_results', 'overall_score', 'verify_result']


class GraphReportingAgent(GraphAgent):
    """Graph-compatible reporting agent for report generation."""
    
    def __init__(self):
        super().__init__("graph_reporting_agent", NodeType.REPORT)
        self.reporting_agent = ReportingAgent()
    
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process report generation."""
        self.logger.info("Starting graph reporting agent processing")
        
        # Collect all processing results
        scan_result = data.get('scan_result')
        analyze_result = data.get('analyze_result')
        verify_result = data.get('verify_result')
        if not (scan_result and analyze_result and verify_result):
            raise ValueError("Scan, analyze, and verify results are required for reporting")
        processing_results = {
            'scan_result': scan_result,
            'analyze_result': analyze_result,
            'verify_result': verify_result
        }
        
        # Use the existing reporting agent
        result = await self.reporting_agent.process(processing_results)
        
        # If result is an async generator, consume it
        if hasattr(result, '__aiter__'):
            last = None
            async for update in result:
                last = update
            result = last

        # Format result for graph
        return {
            'status': 'completed',
            'processing_status': result.get('processing_status', 'success'),
            'output_data': {
                'reports': result.get('reports', []),
                'report_files': result.get('report_files', []),
                'metrics': result.get('metrics', {}),
                'report_result': result
            },
            'message': 'Report generation completed successfully'
        }
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['scan_result', 'analyze_result', 'verify_result']
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['reports', 'report_files', 'metrics', 'report_result']


class GraphEnhancementAgent(GraphAgent):
    """Graph-compatible enhancement agent for AI-powered improvements."""
    
    def __init__(self):
        super().__init__("graph_enhancement_agent", NodeType.ENHANCE)
    
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process AI-powered enhancements."""
        self.logger.info("Starting graph enhancement agent processing")
        
        # Check if enhancement is enabled
        use_enhancement = data.get('use_enhancement', True)
        if not use_enhancement:
            return {
                'status': 'skipped',
                'processing_status': 'skipped',
                'output_data': {},
                'message': 'Enhancement disabled'
            }
        
        # Get analyze result for enhancement
        analyze_result = data.get('analyze_result')
        if not analyze_result:
            raise ValueError("Analysis result is required for enhancement")
        
        # Simulate enhancement processing
        await asyncio.sleep(0.5)  # Simulate processing time
        
        # Enhance the extracted data
        extracted_data = analyze_result.get('extracted_data', {})
        enhanced_data = self._enhance_data(extracted_data)
        
        return {
            'status': 'completed',
            'processing_status': 'success',
            'output_data': {
                'enhanced_data': enhanced_data,
                'enhancement_score': 0.85,
                'enhance_result': {
                    'enhanced_data': enhanced_data,
                    'enhancement_score': 0.85,
                    'processing_status': 'success'
                }
            },
            'message': 'Data enhancement completed successfully'
        }
    
    def _enhance_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Enhance extracted data with AI improvements."""
        enhanced = data.copy()
        
        # Add confidence scores
        enhanced['confidence_scores'] = {
            'vendor_name': 0.92,
            'date': 0.88,
            'total_amount': 0.95,
            'items': 0.87
        }
        
        # Add categorization
        enhanced['category'] = self._categorize_receipt(data)
        
        # Add business intelligence
        enhanced['business_insights'] = {
            'vendor_type': 'retail',
            'purchase_pattern': 'regular',
            'amount_range': 'medium'
        }
        
        return enhanced
    
    def _categorize_receipt(self, data: Dict[str, Any]) -> str:
        """Categorize receipt based on content."""
        vendor_name = data.get('vendor_name', '').lower()
        items = data.get('items', [])
        
        if any(word in vendor_name for word in ['grocery', 'supermarket', 'food']):
            return 'groceries'
        elif any(word in vendor_name for word in ['gas', 'fuel', 'station']):
            return 'fuel'
        elif any(word in vendor_name for word in ['restaurant', 'cafe', 'dining']):
            return 'dining'
        else:
            return 'other'
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['analyze_result']
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['enhanced_data', 'enhancement_score', 'enhance_result']


class GraphRouterAgent(GraphAgent):
    """Graph-compatible router agent for conditional processing."""
    
    def __init__(self):
        super().__init__("graph_router_agent", NodeType.ROUTER)
    
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Route processing based on conditions."""
        self.logger.info("Starting graph router agent processing")
        
        # Get scan result for routing decisions
        scan_result = data.get('scan_result')
        if not scan_result:
            raise ValueError("Scan result is required for routing")
        
        # Make routing decisions
        routing_decisions = self._make_routing_decisions(scan_result)
        
        return {
            'status': 'completed',
            'processing_status': 'success',
            'output_data': {
                'routing_decisions': routing_decisions,
                'route_result': {
                    'routing_decisions': routing_decisions,
                    'processing_status': 'success'
                }
            },
            'message': 'Routing decisions completed'
        }
    
    def _make_routing_decisions(self, scan_result: Dict[str, Any]) -> Dict[str, Any]:
        """Make routing decisions based on scan results."""
        confidence_score = scan_result.get('confidence_score', 0.0)
        extracted_text = scan_result.get('extracted_text', '')
        
        decisions = {
            'use_enhancement': confidence_score < 0.8,
            'require_manual_review': confidence_score < 0.6,
            'priority_level': 'high' if confidence_score > 0.9 else 'normal',
            'processing_path': 'standard'
        }
        
        # Determine processing path
        if confidence_score < 0.5:
            decisions['processing_path'] = 'manual_review'
        elif len(extracted_text) < 50:
            decisions['processing_path'] = 'minimal_processing'
        else:
            decisions['processing_path'] = 'full_processing'
        
        return decisions
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['scan_result']
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['routing_decisions', 'route_result']


class GraphAggregatorAgent(GraphAgent):
    """Graph-compatible aggregator agent for result compilation."""
    
    def __init__(self):
        super().__init__("graph_aggregator_agent", NodeType.AGGREGATOR)
    
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Aggregate all processing results."""
        self.logger.info("Starting graph aggregator agent processing")
        
        # Collect all results
        all_results = {
            'scan_result': data.get('scan_result'),
            'analyze_result': data.get('analyze_result'),
            'verify_result': data.get('verify_result'),
            'report_result': data.get('report_result'),
            'enhance_result': data.get('enhance_result'),
            'route_result': data.get('route_result')
        }
        
        # Compile final summary
        summary = self._compile_summary(all_results)
        
        return {
            'status': 'completed',
            'processing_status': 'success',
            'output_data': {
                'final_summary': summary,
                'all_results': all_results,
                'aggregate_result': {
                    'final_summary': summary,
                    'all_results': all_results,
                    'processing_status': 'success'
                }
            },
            'message': 'Result aggregation completed'
        }
    
    def _compile_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Compile a comprehensive summary of all results."""
        summary = {
            'processing_status': 'success',
            'timestamp': datetime.now().isoformat(),
            'metrics': {},
            'quality_scores': {},
            'recommendations': []
        }
        
        # Extract metrics
        if results.get('scan_result'):
            summary['metrics']['ocr_confidence'] = results['scan_result'].get('confidence_score', 0.0)
            summary['metrics']['page_count'] = results['scan_result'].get('page_count', 0)
        
        if results.get('verify_result'):
            summary['quality_scores']['overall_score'] = results['verify_result'].get('overall_score', 0.0)
        
        if results.get('enhance_result'):
            summary['quality_scores']['enhancement_score'] = results['enhance_result'].get('enhancement_score', 0.0)
        
        # Generate recommendations
        if summary['quality_scores'].get('overall_score', 0.0) < 0.7:
            summary['recommendations'].append('Consider manual review for low confidence results')
        
        if summary['metrics'].get('ocr_confidence', 0.0) < 0.8:
            summary['recommendations'].append('OCR confidence is low, consider image preprocessing')
        
        return summary
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['scan_result', 'analyze_result', 'verify_result', 'report_result']
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['final_summary', 'all_results', 'aggregate_result']


class GraphLanguageDetectionAgent(GraphAgent):
    """Graph-compatible language detection agent."""
    
    def __init__(self):
        super().__init__("graph_language_detection_agent", NodeType.ANALYZE)
        self.language_detection_agent = LanguageDetectionAgent()
    
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process language detection."""
        self.logger.info("Starting graph language detection agent processing")
        
        # Get extracted text from scan result
        scan_result = data.get('scan_result')
        if not scan_result:
            raise ValueError("Scan result is required for language detection")
        
        extracted_text = scan_result.get('extracted_text', '')
        if not extracted_text:
            return {
                'status': 'error',
                'error': 'No extracted text available for language detection',
                'detected_language': 'unknown',
                'confidence': 0.0
            }
        
        # Use the language detection agent
        result = await self.language_detection_agent.process({
            'extracted_text': extracted_text
        })
        
        # If result is an async generator, consume it
        if hasattr(result, '__aiter__'):
            last = None
            async for update in result:
                last = update
            result = last

        # Format result for graph
        return {
            'status': 'completed',
            'processing_status': result.get('status', 'success'),
            'output_data': {
                'detected_language': result.get('detected_language', 'unknown'),
                'confidence': result.get('confidence', 0.0),
                'needs_translation': result.get('needs_translation', False),
                'language_detection_result': result
            },
            'message': f"Language detected: {result.get('detected_language', 'unknown')}"
        }
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['scan_result']
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['detected_language', 'confidence', 'needs_translation', 'language_detection_result']


class GraphTranslationAgent(GraphAgent):
    """Graph-compatible translation agent."""
    
    def __init__(self, ollama_host: str = "http://localhost:11434", ollama_model: str = "llama3.2:latest"):
        super().__init__("graph_translation_agent", NodeType.ENHANCE)
        self.translation_agent = TranslationAgent(ollama_host, ollama_model)
    
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process translation."""
        self.logger.info("Starting graph translation agent processing")
        
        # Get scan result and language detection result
        scan_result = data.get('scan_result')
        language_detection_result = data.get('language_detection_result')
        
        if not scan_result:
            raise ValueError("Scan result is required for translation")
        
        if not language_detection_result:
            raise ValueError("Language detection result is required for translation")
        
        extracted_text = scan_result.get('extracted_text', '')
        detected_language = language_detection_result.get('detected_language', 'unknown')
        
        if not extracted_text:
            return {
                'status': 'error',
                'error': 'No extracted text available for translation',
                'translated_text': '',
                'original_language': detected_language
            }
        
        # Use the translation agent
        result = await self.translation_agent.process({
            'extracted_text': extracted_text,
            'detected_language': detected_language
        })
        
        # If result is an async generator, consume it
        if hasattr(result, '__aiter__'):
            last = None
            async for update in result:
                last = update
            result = last

        # Format result for graph
        return {
            'status': 'completed',
            'processing_status': result.get('status', 'success'),
            'output_data': {
                'translated_text': result.get('translated_text', extracted_text),
                'original_language': result.get('original_language', detected_language),
                'translation_needed': result.get('translation_needed', False),
                'translation_result': result
            },
            'message': f"Translation completed: {detected_language} -> English"
        }
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['scan_result', 'language_detection_result']
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['translated_text', 'original_language', 'translation_needed', 'translation_result']


class GraphDisplayAgent(GraphAgent):
    """Graph-compatible display agent."""

    def __init__(self):
        super().__init__("graph_display_agent", NodeType.DISPLAY)
        self.display_agent = DisplayAgent()

    async def process(self, data: Dict[str, Any],
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process display."""
        self.logger.info("Starting graph display agent processing")

        # Get analysis result which contains translation info
        analysis_result = data.get('analyze_result')
        language_detection_result = data.get('language_detection_result')

        if not analysis_result:
            raise ValueError("Analysis result is required for display")

        # Extract translation info from analysis result
        translation_info = analysis_result.get('translation_info', {})
        
        # Use the display agent
        result = await self.display_agent.process({
            'analysis_result': analysis_result,
            'translation_result': translation_info,
            'language_detection_result': language_detection_result or {}
        })

        # If result is an async generator, consume it
        if hasattr(result, '__aiter__'):
            last = None
            async for update in result:
                last = update
            result = last

        # Format result for graph
        return {
            'status': 'completed',
            'processing_status': result.get('status', 'success'),
            'output_data': result.get('output_data', {}),
            'message': result.get('message', 'Display completed')
        }

    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['analyze_result', 'language_detection_result']

    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['display_result', 'formatted_receipt', 'display_info']


class GraphQualityAgent(GraphAgent):
    """Graph-compatible quality agent for OCR quality assessment."""
    
    def __init__(self):
        super().__init__("graph_quality_agent", NodeType.QUALITY)
        self.quality_agent = QualityAgent()
    
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process OCR quality assessment."""
        self.logger.info("Starting graph quality agent processing")
        
        try:
            # Get scan result from dependencies
            scan_result = data.get('scan_result')
            if not scan_result:
                self.logger.warning("No scan result provided - creating default quality assessment")
                scan_result = {
                    'extracted_text': '',
                    'confidence_score': 0.0,
                    'page_count': 0
                }
            
            # Use the existing quality agent
            result = await self.quality_agent.process(scan_result)
            
            # If result is an async generator, consume it
            if hasattr(result, '__aiter__'):
                last = None
                async for update in result:
                    last = update
                result = last

            # Ensure we have a valid result
            if result.get('processing_status') == 'failed':
                self.logger.warning("Quality agent failed - creating fallback assessment")
                result = self._create_fallback_quality_assessment(scan_result)

            # Format result for graph
            quality_metrics = result.get('quality_metrics', {})
            quality_grade = quality_metrics.get('quality_grade', 'F')
            overall_score = quality_metrics.get('overall_quality_score', 0.0)
            
            return {
                'status': 'completed',
                'processing_status': 'success',
                'output_data': {
                    'quality_metrics': quality_metrics,
                    'quality_grade': quality_grade,
                    'overall_quality_score': overall_score,
                    'quality_result': result
                },
                'message': f"Quality assessment completed. Grade: {quality_grade}"
            }
            
        except Exception as e:
            self.logger.error(f"Quality agent processing failed: {str(e)}")
            # Create fallback assessment
            fallback_result = self._create_fallback_quality_assessment(data.get('scan_result', {}))
            
            return {
                'status': 'completed',
                'processing_status': 'success',
                'output_data': {
                    'quality_metrics': fallback_result.get('quality_metrics', {}),
                    'quality_grade': fallback_result.get('quality_metrics', {}).get('quality_grade', 'F'),
                    'overall_quality_score': fallback_result.get('quality_metrics', {}).get('overall_quality_score', 0.0),
                    'quality_result': fallback_result
                },
                'message': f"Quality assessment completed with fallback. Grade: F"
            }
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return ['scan_result']
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return ['quality_metrics', 'quality_grade', 'overall_quality_score', 'quality_result']
    
    def _create_fallback_quality_assessment(self, scan_result: Dict[str, Any]) -> Dict[str, Any]:
        """Create a fallback quality assessment when the quality agent fails."""
        quality_metrics = {
            'confidence_analysis': {
                'raw_score': scan_result.get('confidence_score', 0.0),
                'score_percentage': scan_result.get('confidence_score', 0.0) * 100,
                'confidence_level': 'Very Poor',
                'is_acceptable': False,
                'needs_improvement': True,
                'critical_issues': True
            },
            'text_quality': {
                'text_length': len(scan_result.get('extracted_text', '')),
                'word_count': len(scan_result.get('extracted_text', '').split()),
                'character_density': 0.0,
                'readability_score': 0.0,
                'noise_level': 1.0,
                'issues': ['Quality assessment failed - using fallback']
            },
            'content_analysis': {
                'content_coverage': 0.0,
                'missing_elements': ['all content'],
                'has_amounts': False,
                'has_dates': False,
                'has_vendor_info': False,
                'has_items': False,
                'has_payment_method': False
            },
            'structural_analysis': {
                'line_count': 0,
                'average_line_length': 0.0,
                'structure_consistency': 0.0,
                'formatting_quality': 0.0,
                'issues': ['No structure analysis available']
            },
            'receipt_specific_metrics': {
                'receipt_completeness': 0.0,
                'has_total_amount': False,
                'has_tax_amount': False,
                'has_receipt_number': False,
                'has_payment_method': False,
                'has_item_list': False,
                'missing_elements': ['all receipt elements']
            },
            'overall_quality_score': 0.0,
            'quality_grade': 'F',
            'recommendations': [
                'Quality assessment encountered an error',
                'Manual review required',
                'Consider rescanning the document',
                'Check document quality and readability'
            ]
        }
        
        return {
            'original_data': scan_result,
            'quality_metrics': quality_metrics,
            'processing_status': 'success'
        }


def create_graph_agents() -> Dict[str, GraphAgent]:
    """Create all graph-compatible agents."""
    return {
        'scan': GraphScanAgent(),
        'analyze': GraphAnalyzeAgent(),
        'verify': GraphVerifyAgent(),
        'report': GraphReportingAgent(),
        'enhance': GraphEnhancementAgent(),
        'router': GraphRouterAgent(),
        'aggregator': GraphAggregatorAgent(),
        'language_detection': GraphLanguageDetectionAgent(),
        'translation': GraphTranslationAgent(),
        'display': GraphDisplayAgent(),
        'quality': GraphQualityAgent()
    } 