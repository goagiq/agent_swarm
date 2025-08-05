"""
Fallback Orchestrator for when Graph Multi-Agent Pattern is not available
"""

import asyncio
import logging
from typing import Dict, Any, List, AsyncGenerator
from datetime import datetime

from agents.scan_agent import ScanAgent
from agents.analyze_agent import AnalyzeAgent
from agents.verify_agent import VerifyAgent
from agents.reporting_agent import ReportingAgent


class FallbackOrchestrator:
    """Simple fallback orchestrator using base agents directly."""
    
    def __init__(self, use_ollama: bool = True, ollama_model: str = "llama2"):
        self.use_ollama = use_ollama
        self.ollama_model = ollama_model
        self.logger = logging.getLogger("fallback_orchestrator")
        
        # Initialize base agents
        self.scan_agent = ScanAgent()
        self.analyze_agent = AnalyzeAgent()
        self.verify_agent = VerifyAgent()
        self.reporting_agent = ReportingAgent()
        
        self.logger.info("Fallback orchestrator initialized with base agents")
    
    async def process_receipt(self, pdf_path: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Process a single receipt using base agents."""
        self.logger.info(f"Processing receipt with fallback orchestrator: {pdf_path}")
        
        try:
            # Step 1: Scan
            yield {
                'step': 'scan',
                'status': 'started',
                'message': f'Starting OCR scan of {pdf_path}',
                'processing_mode': 'fallback',
                'timestamp': datetime.now().isoformat()
            }
            
            scan_result = await self.scan_agent.process({'pdf_path': pdf_path})
            if scan_result.get('processing_status') != 'success':
                raise Exception(f"Scan failed: {scan_result.get('error')}")
            
            yield {
                'step': 'scan',
                'status': 'completed',
                'message': 'OCR scan completed successfully',
                'processing_mode': 'fallback',
                'confidence_score': scan_result.get('confidence_score', 0.0),
                'timestamp': datetime.now().isoformat()
            }
            
            # Step 2: Analyze
            yield {
                'step': 'analyze',
                'status': 'started',
                'message': 'Starting text analysis',
                'processing_mode': 'fallback',
                'timestamp': datetime.now().isoformat()
            }
            
            analyze_result = await self.analyze_agent.process(scan_result)
            if analyze_result.get('processing_status') != 'success':
                raise Exception(f"Analysis failed: {analyze_result.get('error')}")
            
            yield {
                'step': 'analyze',
                'status': 'completed',
                'message': 'Text analysis completed successfully',
                'processing_mode': 'fallback',
                'extraction_quality': analyze_result.get('extraction_quality', 'LOW'),
                'timestamp': datetime.now().isoformat()
            }
            
            # Step 3: Verify
            yield {
                'step': 'verify',
                'status': 'started',
                'message': 'Starting data verification',
                'processing_mode': 'fallback',
                'timestamp': datetime.now().isoformat()
            }
            
            verify_result = await self.verify_agent.process(analyze_result)
            if verify_result.get('processing_status') != 'success':
                raise Exception(f"Verification failed: {verify_result.get('error')}")
            
            yield {
                'step': 'verify',
                'status': 'completed',
                'message': 'Data verification completed successfully',
                'processing_mode': 'fallback',
                'overall_score': verify_result.get('verification_results', {}).get('overall_score', 0.0),
                'timestamp': datetime.now().isoformat()
            }
            
            # Step 4: Report
            yield {
                'step': 'report',
                'status': 'started',
                'message': 'Starting report generation',
                'processing_mode': 'fallback',
                'timestamp': datetime.now().isoformat()
            }
            
            processing_results = {
                'scan_result': scan_result,
                'analyze_result': analyze_result,
                'verify_result': verify_result
            }
            
            report_result = await self.reporting_agent.process(processing_results)
            
            yield {
                'step': 'report',
                'status': 'completed',
                'message': 'Report generation completed successfully',
                'processing_mode': 'fallback',
                'timestamp': datetime.now().isoformat()
            }
            
            # Final completion
            yield {
                'step': 'complete',
                'status': 'completed',
                'message': 'Receipt processing completed successfully',
                'processing_status': 'success',
                'scan_result': scan_result,
                'analyze_result': analyze_result,
                'verify_result': verify_result,
                'report_result': report_result,
                'processing_mode': 'fallback',
                'ollama_enhanced': False,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Fallback processing failed: {str(e)}")
            yield {
                'step': 'error',
                'status': 'failed',
                'processing_status': 'failed',
                'error': str(e),
                'processing_mode': 'fallback',
                'timestamp': datetime.now().isoformat()
            }
    
    async def process_multiple_receipts(self, pdf_paths: List[str]) -> AsyncGenerator[Dict[str, Any], None]:
        """Process multiple receipts using fallback orchestrator."""
        self.logger.info(f"Processing {len(pdf_paths)} receipts with fallback orchestrator")
        
        try:
            yield {
                'status': 'started',
                'message': f'Starting fallback processing of {len(pdf_paths)} receipts',
                'total_receipts': len(pdf_paths),
                'processing_mode': 'fallback',
                'timestamp': datetime.now().isoformat()
            }
            
            # Process receipts in parallel
            tasks = [self.process_receipt(pdf_path) for pdf_path in pdf_paths]
            results = []
            
            # Collect results as they complete
            for i, task in enumerate(asyncio.as_completed(tasks)):
                try:
                    result_data = None
                    async for update in await task:
                        result_data = update
                        yield {
                            'receipt_index': i,
                            'pdf_path': pdf_paths[i],
                            **update
                        }
                    
                    if result_data:
                        results.append({
                            'pdf_path': pdf_paths[i],
                            'result': result_data
                        })
                
                except Exception as e:
                    results.append({
                        'pdf_path': pdf_paths[i],
                        'error': str(e)
                    })
            
            # Compile final summary
            successful_results = [
                r for r in results 
                if 'result' in r and r['result'].get('processing_status') == 'success'
            ]
            failed_results = [
                r for r in results 
                if 'error' in r or (r.get('result', {}).get('processing_status') != 'success')
            ]
            
            yield {
                'status': 'completed',
                'message': f'Fallback processing completed: {len(successful_results)} successful, {len(failed_results)} failed',
                'total_receipts': len(pdf_paths),
                'successful': len(successful_results),
                'failed': len(failed_results),
                'successful_results': successful_results,
                'failed_results': failed_results,
                'processing_mode': 'fallback',
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Multi-receipt fallback processing failed: {str(e)}")
            yield {
                'status': 'error',
                'error': str(e),
                'processing_mode': 'fallback',
                'timestamp': datetime.now().isoformat()
            }
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get system status for fallback orchestrator."""
        return {
            'processing_mode': 'fallback',
            'orchestrator_type': 'fallback',
            'use_ollama': self.use_ollama,
            'ollama_model': self.ollama_model if self.use_ollama else None,
            'use_graph': False,
            'use_enhancement': False,
            'mcp_enabled': False,
            'mcp_server_url': None,
            'agent_count': 4,
            'agents': {
                'scan': 'ScanAgent',
                'analyze': 'AnalyzeAgent', 
                'verify': 'VerifyAgent',
                'report': 'ReportingAgent'
            }
        } 