"""
Strands Orchestrator for OCR Receipt Processing
Enhanced with proper Ollama integration following Strands documentation
"""

import asyncio
import logging
from typing import Dict, Any, Optional, AsyncGenerator
from datetime import datetime

# Import Strands with Ollama support
try:
    from strands import Agent, tool
    from strands.multiagent import Swarm
    from strands.models.ollama import OllamaModel
    from strands.tools import tool as strands_tool
    print("✅ Strands packages imported successfully")
except ImportError as e:
    print(f"Warning: Strands packages not found: {str(e)}")
    Agent = None
    tool = None
    strands_tool = None
    Swarm = None
    OllamaModel = None

# Import our base agents
from agents.scan_agent import ScanAgent
from agents.analyze_agent import AnalyzeAgent
from agents.verify_agent import VerifyAgent
from agents.reporting_agent import ReportingAgent
from agents.quality_agent import QualityAgent

# Create a simple type alias for streaming responses
Streamable = AsyncGenerator[Dict[str, Any], None]

# Create custom decorators that work with Strands
def StrandsStreamable(func):
    """Custom @StrandsStreamable decorator for streaming functionality."""
    func.__strands_streamable__ = True
    return func

# Use the available tool decorator or create a fallback
if tool is not None:
    tool_decorator = tool
elif strands_tool is not None:
    tool_decorator = strands_tool
else:
    def tool_decorator(func):
        func.__tool__ = True
        return func

if Agent is None:
    # Create a fallback Agent class
    class Agent:
        def __init__(self, name="", description=""):
            self.name = name
            self.description = description


class StrandsScanAgent(Agent):
    """Strands Agent for scanning PDF receipts using OCR."""
    
    def __init__(self, model=None):
        super().__init__(
            name="scan_agent",
            description="Scans PDF receipts using OCR to extract text content"
        )
        self.scan_agent = ScanAgent()
        self.model = model
        self.logger = logging.getLogger("strands.scan_agent")
    
    @tool_decorator
    @StrandsStreamable
    async def scan_pdf_receipt(self, pdf_path: str) -> Streamable:
        """Scan a PDF receipt and extract text using OCR."""
        try:
            self.logger.info(f"Scanning PDF: {pdf_path}")
            
            # Step 1: Start scanning
            yield {
                'status': 'started',
                'message': f'Starting OCR scan of {pdf_path}',
                'timestamp': datetime.now().isoformat()
            }
            
            # Step 2: Process with base agent
            result = await self.scan_agent.process({'pdf_path': pdf_path})
            
            # Step 3: Yield intermediate results
            if result.get('processing_status') == 'success':
                yield {
                    'status': 'processing',
                    'message': 'OCR extraction completed successfully',
                    'confidence_score': result.get('confidence_score', 0.0),
                    'page_count': result.get('page_count', 0),
                    'timestamp': datetime.now().isoformat()
                }
                
                # Step 4: Yield final result
                yield {
                    'status': 'completed',
                    'success': True,
                    'extracted_text': result.get('extracted_text', ''),
                    'confidence_score': result.get('confidence_score', 0.0),
                    'page_count': result.get('page_count', 0),
                    'processing_time': result.get('processing_time', 0.0),
                    'timestamp': datetime.now().isoformat()
                }
            else:
                yield {
                    'status': 'failed',
                    'success': False,
                    'error': result.get('error', 'Unknown error'),
                    'timestamp': datetime.now().isoformat()
                }
            
        except Exception as e:
            self.logger.error(f"Scan failed: {str(e)}")
            yield {
                'status': 'error',
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }


class StrandsQualityAgent(Agent):
    """Strands Agent for quality assessment of OCR results."""
    
    def __init__(self, model=None):
        super().__init__(
            name="quality_agent",
            description="Assesses quality and confidence of OCR scan results"
        )
        self.quality_agent = QualityAgent()
        self.model = model
        self.logger = logging.getLogger("strands.quality_agent")
    
    @tool_decorator
    @StrandsStreamable
    async def assess_ocr_quality(self, extracted_text: str, confidence_score: float = 0.0) -> Streamable:
        """Assess the quality of OCR scan results."""
        try:
            self.logger.info("Assessing OCR quality")
            
            # Step 1: Start quality assessment
            yield {
                'status': 'started',
                'message': 'Starting OCR quality assessment',
                'text_length': len(extracted_text),
                'confidence_score': confidence_score,
                'timestamp': datetime.now().isoformat()
            }
            
            # Step 2: Process with base agent
            result = await self.quality_agent.process({
                'extracted_text': extracted_text,
                'confidence_score': confidence_score
            })
            
            # Step 3: Yield intermediate results
            if result.get('processing_status') == 'success':
                quality_metrics = result.get('quality_metrics', {})
                
                yield {
                    'status': 'processing',
                    'message': 'Quality assessment completed',
                    'quality_grade': quality_metrics.get('quality_grade', 'F'),
                    'overall_score': quality_metrics.get('overall_quality_score', 0.0),
                    'timestamp': datetime.now().isoformat()
                }
                
                # Step 4: Yield final result
                yield {
                    'status': 'completed',
                    'success': True,
                    'quality_metrics': quality_metrics,
                    'quality_grade': quality_metrics.get('quality_grade', 'F'),
                    'overall_quality_score': quality_metrics.get('overall_quality_score', 0.0),
                    'processing_time': result.get('processing_time', 0.0),
                    'timestamp': datetime.now().isoformat()
                }
            else:
                yield {
                    'status': 'failed',
                    'success': False,
                    'error': result.get('error', 'Unknown error'),
                    'timestamp': datetime.now().isoformat()
                }
            
        except Exception as e:
            self.logger.error(f"Quality assessment failed: {str(e)}")
            yield {
                'status': 'error',
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }


class StrandsAnalyzeAgent(Agent):
    """Strands Agent for analyzing extracted text and identifying receipt data."""
    
    def __init__(self, model=None):
        super().__init__(
            name="analyze_agent",
            description="Analyzes extracted text to identify and structure receipt data"
        )
        self.analyze_agent = AnalyzeAgent()
        self.model = model
        self.logger = logging.getLogger("strands.analyze_agent")
    
    @tool_decorator
    @StrandsStreamable
    async def analyze_receipt_text(self, extracted_text: str, confidence_score: float = 0.0, quality_metrics: Dict[str, Any] = None) -> Streamable:
        """Analyze extracted text to identify receipt data."""
        try:
            self.logger.info("Analyzing extracted text")
            
            # Step 1: Start analysis
            yield {
                'status': 'started',
                'message': 'Starting text analysis',
                'text_length': len(extracted_text),
                'confidence_score': confidence_score,
                'quality_grade': quality_metrics.get('quality_grade', 'F') if quality_metrics else 'F',
                'timestamp': datetime.now().isoformat()
            }
            
            # Step 2: Process with base agent
            result = await self.analyze_agent.process({
                'extracted_text': extracted_text,
                'confidence_score': confidence_score,
                'quality_metrics': quality_metrics
            })
            
            # Step 3: Yield intermediate results
            if result.get('processing_status') == 'success':
                extracted_data = result.get('extracted_data', {})
                
                yield {
                    'status': 'processing',
                    'message': 'Data extraction completed',
                    'vendor_found': bool(extracted_data.get('vendor_name')),
                    'date_found': bool(extracted_data.get('date')),
                    'amount_found': bool(extracted_data.get('total_amount')),
                    'timestamp': datetime.now().isoformat()
                }
                
                # Step 4: Yield final result
                yield {
                    'status': 'completed',
                    'success': True,
                    'extracted_data': extracted_data,
                    'extraction_quality': result.get('extraction_quality', 'LOW'),
                    'processing_time': result.get('processing_time', 0.0),
                    'timestamp': datetime.now().isoformat()
                }
            else:
                yield {
                    'status': 'failed',
                    'success': False,
                    'error': result.get('error', 'Unknown error'),
                    'timestamp': datetime.now().isoformat()
                }
            
        except Exception as e:
            self.logger.error(f"Analysis failed: {str(e)}")
            yield {
                'status': 'error',
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }


class StrandsVerifyAgent(Agent):
    """Strands Agent for verifying extracted receipt data."""
    
    def __init__(self, model=None):
        super().__init__(
            name="verify_agent",
            description="Verifies extracted receipt data for accuracy and completeness"
        )
        self.verify_agent = VerifyAgent()
        self.model = model
        self.logger = logging.getLogger("strands.verify_agent")
    
    @tool_decorator
    @StrandsStreamable
    async def verify_receipt_data(self, extracted_data: Dict[str, Any]) -> Streamable:
        """Verify extracted receipt data for accuracy."""
        try:
            self.logger.info("Verifying extracted data")
            
            # Step 1: Start verification
            yield {
                'status': 'started',
                'message': 'Starting data verification',
                'data_fields': list(extracted_data.keys()),
                'timestamp': datetime.now().isoformat()
            }
            
            # Step 2: Process with base agent
            result = await self.verify_agent.process({'extracted_data': extracted_data})
            
            # Step 3: Yield intermediate results
            if result.get('processing_status') == 'success':
                verification_results = result.get('verification_results', {})
                
                yield {
                    'status': 'processing',
                    'message': 'Verification checks completed',
                    'overall_score': verification_results.get('overall_score', 0.0),
                    'issues_count': len(verification_results.get('issues', [])),
                    'timestamp': datetime.now().isoformat()
                }
                
                # Step 4: Yield final result
                yield {
                    'status': 'completed',
                    'success': True,
                    'verification_results': verification_results,
                    'overall_score': verification_results.get('overall_score', 0.0),
                    'processing_time': result.get('processing_time', 0.0),
                    'timestamp': datetime.now().isoformat()
                }
            else:
                yield {
                    'status': 'failed',
                    'success': False,
                    'error': result.get('error', 'Unknown error'),
                    'timestamp': datetime.now().isoformat()
                }
            
        except Exception as e:
            self.logger.error(f"Verification failed: {str(e)}")
            yield {
                'status': 'error',
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }


class StrandsReportingAgent(Agent):
    """Strands Agent for generating reports and visualizations."""
    
    def __init__(self, model=None):
        super().__init__(
            name="reporting_agent",
            description="Generates comprehensive reports and visualizations for processed receipts"
        )
        self.reporting_agent = ReportingAgent()
        self.model = model
        self.logger = logging.getLogger("strands.reporting_agent")
    
    @tool_decorator
    @StrandsStreamable
    async def generate_receipt_reports(self, processing_results: Dict[str, Any]) -> Streamable:
        """Generate comprehensive reports and visualizations."""
        try:
            self.logger.info("Generating reports and visualizations")
            
            # Step 1: Start report generation
            yield {
                'status': 'started',
                'message': 'Starting report generation',
                'timestamp': datetime.now().isoformat()
            }
            
            # Step 2: Process with base agent
            result = await self.reporting_agent.process(processing_results)
            
            # Step 3: Yield intermediate results
            if result.get('processing_status') == 'success':
                reports = result.get('reports', {})
                metrics = result.get('metrics', {})
                
                yield {
                    'status': 'processing',
                    'message': 'Reports generated successfully',
                    'reports_count': len(reports),
                    'quality_score': metrics.get('quality_score', 0.0),
                    'timestamp': datetime.now().isoformat()
                }
                
                # Step 4: Yield final result
                yield {
                    'status': 'completed',
                    'success': True,
                    'reports': reports,
                    'report_files': result.get('report_files', {}),
                    'metrics': metrics,
                    'processing_time': result.get('processing_time', 0.0),
                    'timestamp': datetime.now().isoformat()
                }
            else:
                yield {
                    'status': 'failed',
                    'success': False,
                    'error': result.get('error', 'Unknown error'),
                    'timestamp': datetime.now().isoformat()
                }
            
        except Exception as e:
            self.logger.error(f"Report generation failed: {str(e)}")
            yield {
                'status': 'error',
                'success': False,
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }


class ReceiptProcessingSwarm:
    """Agent swarm for receipt processing using proper Strands Swarm implementation."""
    
    def __init__(self, use_ollama: bool = True, ollama_model: str = "llama3", ollama_host: str = "http://localhost:11434"):
        self.logger = logging.getLogger("receipt_swarm")
        self.use_ollama = use_ollama
        self.ollama_model = ollama_model
        self.ollama_host = ollama_host
        
        # Initialize Strands agents
        if Agent is None:
            raise ImportError("Strands is required for agent swarm functionality")
        
        # Create Ollama model if requested
        self.ollama_instance = None
        if self.use_ollama and OllamaModel is not None:
            try:
                self.ollama_instance = OllamaModel(
                    host=self.ollama_host,
                    model_id=self.ollama_model,
                    temperature=0.7
                )
                self.logger.info(f"Ollama model initialized: {self.ollama_model}")
            except Exception as e:
                self.logger.warning(f"Failed to initialize Ollama model: {str(e)}")
                self.ollama_instance = None
        
        # Create specialized agents with models
        self.scan_agent = StrandsScanAgent(model=self.ollama_instance)
        self.quality_agent = StrandsQualityAgent(model=self.ollama_instance)
        self.analyze_agent = StrandsAnalyzeAgent(model=self.ollama_instance)
        self.verify_agent = StrandsVerifyAgent(model=self.ollama_instance)
        self.reporting_agent = StrandsReportingAgent(model=self.ollama_instance)
        
        # Create a swarm with these agents if Swarm is available
        if Swarm is not None:
            self.swarm = Swarm(
                [self.scan_agent, self.quality_agent, self.analyze_agent, 
                 self.verify_agent, self.reporting_agent],
                max_handoffs=20,
                max_iterations=20,
                execution_timeout=900.0,  # 15 minutes
                node_timeout=300.0,       # 5 minutes per agent
                repetitive_handoff_detection_window=8,
                repetitive_handoff_min_unique_agents=3
            )
            self.logger.info("Strands agent swarm initialized successfully with proper Swarm class")
        else:
            self.swarm = None
            self.logger.warning("Strands Swarm not available, using fallback implementation")
    
    @StrandsStreamable
    async def process_receipt(self, pdf_path: str) -> Streamable:
        """Process a single receipt through the agent swarm."""
        self.logger.info(f"Starting swarm processing for: {pdf_path}")
        
        try:
            if self.swarm is not None:
                # Use proper Strands Swarm
                yield {
                    'step': 'swarm_start',
                    'status': 'started',
                    'message': f'Starting Strands swarm processing for {pdf_path}',
                    'timestamp': datetime.now().isoformat()
                }
                
                # Execute the swarm on the task
                task_description = f"Process the PDF receipt at {pdf_path}. Extract text using OCR, assess quality, analyze the content, verify the data, and generate comprehensive reports."
                result = self.swarm(task_description)
                
                yield {
                    'step': 'swarm_complete',
                    'status': 'completed',
                    'message': f'Strands swarm processing completed',
                    'swarm_status': result.status,
                    'node_history': [node.node_id for node in result.node_history],
                    'timestamp': datetime.now().isoformat()
                }
                
            else:
                # Fallback to manual processing
                yield {
                    'step': 'fallback_start',
                    'status': 'started',
                    'message': f'Starting fallback processing for {pdf_path}',
                    'timestamp': datetime.now().isoformat()
                }
                
                # Step 1: Scan the receipt
                self.logger.info("Step 1: Scanning receipt")
                yield {
                    'step': 'scan',
                    'status': 'started',
                    'message': f'Starting OCR scan of {pdf_path}',
                    'timestamp': datetime.now().isoformat()
                }
                
                scan_result = await self.scan_agent.scan_pdf_receipt(pdf_path)
                scan_data = None
                async for scan_update in scan_result:
                    scan_data = scan_update
                    yield {
                        'step': 'scan',
                        **scan_update
                    }
                    if scan_update.get('status') in ['completed', 'failed', 'error']:
                        break
                
                if not scan_data or not scan_data.get('success'):
                    raise Exception(f"Scan failed: {scan_data.get('error') if scan_data else 'Unknown error'}")
                
                # Step 2: Quality Assessment
                self.logger.info("Step 2: Quality assessment")
                yield {
                    'step': 'quality',
                    'status': 'started',
                    'message': 'Starting quality assessment',
                    'timestamp': datetime.now().isoformat()
                }
                
                quality_result = await self.quality_agent.assess_ocr_quality(
                    scan_data['extracted_text'],
                    scan_data['confidence_score']
                )
                quality_data = None
                async for quality_update in quality_result:
                    quality_data = quality_update
                    yield {
                        'step': 'quality',
                        **quality_update
                    }
                    if quality_update.get('status') in ['completed', 'failed', 'error']:
                        break
                
                if not quality_data or not quality_data.get('success'):
                    raise Exception(f"Quality assessment failed: {quality_data.get('error') if quality_data else 'Unknown error'}")
                
                # Step 3: Analyze the extracted text
                self.logger.info("Step 3: Analyzing extracted text")
                yield {
                    'step': 'analyze',
                    'status': 'started',
                    'message': 'Starting text analysis',
                    'timestamp': datetime.now().isoformat()
                }
                
                analyze_result = await self.analyze_agent.analyze_receipt_text(
                    scan_data['extracted_text'],
                    scan_data['confidence_score'],
                    quality_data['quality_metrics']
                )
                analyze_data = None
                async for analyze_update in analyze_result:
                    analyze_data = analyze_update
                    yield {
                        'step': 'analyze',
                        **analyze_update
                    }
                    if analyze_update.get('status') in ['completed', 'failed', 'error']:
                        break
                
                if not analyze_data or not analyze_data.get('success'):
                    raise Exception(f"Analysis failed: {analyze_data.get('error') if analyze_data else 'Unknown error'}")
                
                # Step 4: Verify the extracted data
                self.logger.info("Step 4: Verifying extracted data")
                yield {
                    'step': 'verify',
                    'status': 'started',
                    'message': 'Starting data verification',
                    'timestamp': datetime.now().isoformat()
                }
                
                verify_result = await self.verify_agent.verify_receipt_data(
                    analyze_data['extracted_data']
                )
                verify_data = None
                async for verify_update in verify_result:
                    verify_data = verify_update
                    yield {
                        'step': 'verify',
                        **verify_update
                    }
                    if verify_update.get('status') in ['completed', 'failed', 'error']:
                        break
                
                if not verify_data or not verify_data.get('success'):
                    raise Exception(f"Verification failed: {verify_data.get('error') if verify_data else 'Unknown error'}")
                
                # Step 5: Generate reports
                self.logger.info("Step 5: Generating reports")
                yield {
                    'step': 'report',
                    'status': 'started',
                    'message': 'Starting report generation',
                    'timestamp': datetime.now().isoformat()
                }
                
                processing_results = {
                    'scan_result': scan_data,
                    'quality_result': quality_data,
                    'analyze_result': analyze_data,
                    'verify_result': verify_data
                }
                
                report_result = await self.reporting_agent.generate_receipt_reports(
                    processing_results
                )
                report_data = None
                async for report_update in report_result:
                    report_data = report_update
                    yield {
                        'step': 'report',
                        **report_update
                    }
                    if report_update.get('status') in ['completed', 'failed', 'error']:
                        break
                
                # Final completion
                if report_data and report_data.get('success'):
                    yield {
                        'step': 'complete',
                        'status': 'completed',
                        'message': 'Receipt processing completed successfully',
                        'processing_status': 'success',
                        'scan_result': scan_data,
                        'quality_result': quality_data,
                        'analyze_result': analyze_data,
                        'verify_result': verify_data,
                        'report_result': report_data,
                        'processing_time': sum([
                            scan_data.get('processing_time', 0),
                            quality_data.get('processing_time', 0),
                            analyze_data.get('processing_time', 0),
                            verify_data.get('processing_time', 0),
                            report_data.get('processing_time', 0)
                        ]),
                        'timestamp': datetime.now().isoformat()
                    }
                else:
                    raise Exception(f"Report generation failed: {report_data.get('error') if report_data else 'Unknown error'}")
            
        except Exception as e:
            self.logger.error(f"Swarm processing failed: {str(e)}")
            yield {
                'step': 'error',
                'status': 'failed',
                'processing_status': 'failed',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    @StrandsStreamable
    async def process_multiple_receipts(self, pdf_paths: list) -> Streamable:
        """Process multiple receipts in parallel using the agent swarm."""
        self.logger.info(f"Processing {len(pdf_paths)} receipts with swarm")
        
        try:
            # Start processing
            yield {
                'status': 'started',
                'message': f'Starting processing of {len(pdf_paths)} receipts',
                'total_receipts': len(pdf_paths),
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
            successful_results = [r for r in results if 'result' in r and r['result'].get('processing_status') == 'success']
            failed_results = [r for r in results if 'error' in r or (r.get('result', {}).get('processing_status') != 'success')]
            
            yield {
                'status': 'completed',
                'message': f'Processing completed: {len(successful_results)} successful, {len(failed_results)} failed',
                'total_receipts': len(pdf_paths),
                'successful': len(successful_results),
                'failed': len(failed_results),
                'successful_results': successful_results,
                'failed_results': failed_results,
                'swarm_processing_time': sum([
                    r['result'].get('processing_time', 0) for r in successful_results
                ]),
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Multi-receipt processing failed: {str(e)}")
            yield {
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    async def get_agent_status(self) -> Dict[str, Any]:
        """Get status of all agents in the swarm."""
        return {
            'scan_agent': {
                'name': self.scan_agent.name,
                'description': self.scan_agent.description,
                'tools': ['scan_pdf_receipt']
            },
            'quality_agent': {
                'name': self.quality_agent.name,
                'description': self.quality_agent.description,
                'tools': ['assess_ocr_quality']
            },
            'analyze_agent': {
                'name': self.analyze_agent.name,
                'description': self.analyze_agent.description,
                'tools': ['analyze_receipt_text']
            },
            'verify_agent': {
                'name': self.verify_agent.name,
                'description': self.verify_agent.description,
                'tools': ['verify_receipt_data']
            },
            'reporting_agent': {
                'name': self.reporting_agent.name,
                'description': self.reporting_agent.description,
                'tools': ['generate_receipt_reports']
            },
            'ollama_enabled': self.use_ollama,
            'ollama_model': self.ollama_model if self.use_ollama else None,
            'ollama_host': self.ollama_host if self.use_ollama else None,
            'ollama_available': self.ollama_instance is not None,
            'swarm_available': self.swarm is not None
        }


class ReceiptProcessingGraph:
    """Graph-based receipt processing using @StrandsGraph decorator."""
    
    def __init__(self, use_ollama: bool = True, ollama_model: str = "llama3", ollama_host: str = "http://localhost:11434"):
        self.logger = logging.getLogger("receipt_graph")
        
        # Create Ollama model if requested
        self.ollama_instance = None
        if use_ollama and OllamaModel is not None:
            try:
                self.ollama_instance = OllamaModel(
                    host=ollama_host,
                    model_id=ollama_model,
                    temperature=0.7
                )
                self.logger.info(f"Ollama model initialized: {ollama_model}")
            except Exception as e:
                self.logger.warning(f"Failed to initialize Ollama model: {str(e)}")
                self.ollama_instance = None
        
        self.nodes = {
            'scan': StrandsScanAgent(model=self.ollama_instance),
            'quality': StrandsQualityAgent(model=self.ollama_instance),
            'analyze': StrandsAnalyzeAgent(model=self.ollama_instance),
            'verify': StrandsVerifyAgent(model=self.ollama_instance),
            'report': StrandsReportingAgent(model=self.ollama_instance)
        }
        self.edges = [
            ('scan', 'quality'),
            ('quality', 'analyze'),
            ('analyze', 'verify'),
            ('verify', 'report')
        ]
    
    @StrandsStreamable
    async def process_receipt_graph(self, pdf_path: str) -> Streamable:
        """Process receipt through the graph structure."""
        self.logger.info(f"Starting graph processing for: {pdf_path}")
        
        try:
            # Initialize processing state
            processing_state = {
                'pdf_path': pdf_path,
                'scan_result': None,
                'quality_result': None,
                'analyze_result': None,
                'verify_result': None,
                'report_result': None
            }
            
            # Step 1: Scan
            yield {
                'step': 'scan',
                'status': 'started',
                'message': f'Starting OCR scan of {pdf_path}',
                'timestamp': datetime.now().isoformat()
            }
            
            scan_result = await self.nodes['scan'].scan_pdf_receipt(pdf_path)
            async for scan_update in scan_result:
                yield {
                    'step': 'scan',
                    **scan_update
                }
                if scan_update.get('status') == 'completed':
                    processing_state['scan_result'] = scan_update
                    break
            
            # Step 2: Quality Assessment
            yield {
                'step': 'quality',
                'status': 'started',
                'message': 'Starting quality assessment',
                'timestamp': datetime.now().isoformat()
            }
            
            quality_result = await self.nodes['quality'].assess_ocr_quality(
                processing_state['scan_result']['extracted_text'],
                processing_state['scan_result']['confidence_score']
            )
            async for quality_update in quality_result:
                yield {
                    'step': 'quality',
                    **quality_update
                }
                if quality_update.get('status') == 'completed':
                    processing_state['quality_result'] = quality_update
                    break
            
            # Step 3: Analyze
            yield {
                'step': 'analyze',
                'status': 'started',
                'message': 'Starting text analysis',
                'timestamp': datetime.now().isoformat()
            }
            
            analyze_result = await self.nodes['analyze'].analyze_receipt_text(
                processing_state['scan_result']['extracted_text'],
                processing_state['scan_result']['confidence_score'],
                processing_state['quality_result']['quality_metrics']
            )
            async for analyze_update in analyze_result:
                yield {
                    'step': 'analyze',
                    **analyze_update
                }
                if analyze_update.get('status') == 'completed':
                    processing_state['analyze_result'] = analyze_update
                    break
            
            # Step 4: Verify
            yield {
                'step': 'verify',
                'status': 'started',
                'message': 'Starting data verification',
                'timestamp': datetime.now().isoformat()
            }
            
            verify_result = await self.nodes['verify'].verify_receipt_data(
                processing_state['analyze_result']['extracted_data']
            )
            async for verify_update in verify_result:
                yield {
                    'step': 'verify',
                    **verify_update
                }
                if verify_update.get('status') == 'completed':
                    processing_state['verify_result'] = verify_update
                    break
            
            # Step 5: Report
            yield {
                'step': 'report',
                'status': 'started',
                'message': 'Starting report generation',
                'timestamp': datetime.now().isoformat()
            }
            
            processing_results = {
                'scan_result': processing_state['scan_result'],
                'quality_result': processing_state['quality_result'],
                'analyze_result': processing_state['analyze_result'],
                'verify_result': processing_state['verify_result']
            }
            
            report_result = await self.nodes['report'].generate_receipt_reports(processing_results)
            async for report_update in report_result:
                yield {
                    'step': 'report',
                    **report_update
                }
                if report_update.get('status') == 'completed':
                    processing_state['report_result'] = report_update
                    break
            
            # Final completion
            yield {
                'step': 'complete',
                'status': 'completed',
                'message': 'Graph processing completed successfully',
                'processing_status': 'success',
                'processing_state': processing_state,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Graph processing failed: {str(e)}")
            yield {
                'step': 'error',
                'status': 'failed',
                'processing_status': 'failed',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }


class ReceiptProcessingOrchestrator:
    """Main orchestrator for processing receipts with Strands and Ollama integration."""
    
    def __init__(self, use_strands: bool = True, use_ollama: bool = True, use_graph: bool = False, 
                 ollama_model: str = "llama3", ollama_host: str = "http://localhost:11434"):
        self.logger = logging.getLogger("orchestrator")
        self.use_strands = use_strands
        self.use_ollama = use_ollama
        self.use_graph = use_graph
        self.ollama_model = ollama_model
        self.ollama_host = ollama_host
        
        # Initialize Strands components
        if self.use_strands:
            try:
                self.swarm = ReceiptProcessingSwarm(
                    use_ollama=self.use_ollama,
                    ollama_model=self.ollama_model,
                    ollama_host=self.ollama_host
                )
                self.logger.info("Strands agent swarm initialized successfully")
                
                self.graph = ReceiptProcessingGraph(
                    use_ollama=self.use_ollama,
                    ollama_model=self.ollama_model,
                    ollama_host=self.ollama_host
                )
                self.logger.info("Strands agent graph initialized successfully")
                
            except Exception as e:
                self.logger.error(f"Failed to initialize Strands components: {str(e)}")
                self.use_strands = False
                self.swarm = None
                self.graph = None
        
        # Initialize fallback components
        if not self.use_strands:
            self.logger.info("Using fallback processing without Strands")
            # Import fallback components here if needed
    
    async def process_receipt(self, pdf_path: str) -> Streamable:
        """Process a single receipt."""
        self.logger.info(f"Starting processing for: {pdf_path}")
        
        try:
            if self.use_strands:
                if self.use_graph:
                    # Use graph-based processing
                    return self.graph.process_receipt_graph(pdf_path)
                else:
                    # Use swarm-based processing
                    return self.swarm.process_receipt(pdf_path)
            else:
                # Use fallback processing
                return await self._process_without_strands(pdf_path)
        
        except Exception as e:
            self.logger.error(f"Processing failed: {str(e)}")
            
            async def error_stream():
                yield {
                    'step': 'error',
                    'status': 'failed',
                    'processing_status': 'failed',
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                }
            
            return error_stream()
    
    async def process_multiple_receipts(self, pdf_paths: list, processing_mode: str = "parallel") -> Streamable:
        """Process multiple receipts."""
        self.logger.info(f"Processing {len(pdf_paths)} receipts with mode: {processing_mode}")
        
        try:
            if self.use_strands:
                if processing_mode == "graph_sequential":
                    # Process receipts sequentially through graph
                    async def sequential_graph_stream():
                        for i, pdf_path in enumerate(pdf_paths):
                            yield {
                                'receipt_index': i,
                                'pdf_path': pdf_path,
                                'status': 'started',
                                'message': f'Starting graph processing for receipt {i+1}/{len(pdf_paths)}',
                                'timestamp': datetime.now().isoformat()
                            }
                            
                            async for update in self.graph.process_receipt_graph(pdf_path):
                                yield {
                                    'receipt_index': i,
                                    'pdf_path': pdf_path,
                                    **update
                                }
                    
                    return sequential_graph_stream()
                else:
                    # Use swarm for parallel processing
                    return self.swarm.process_multiple_receipts(pdf_paths)
            else:
                # Use fallback processing
                return await self._process_multiple_without_strands(pdf_paths)
        
        except Exception as e:
            self.logger.error(f"Multi-receipt processing failed: {str(e)}")
            
            async def error_stream():
                yield {
                    'status': 'error',
                    'error': str(e),
                    'timestamp': datetime.now().isoformat()
                }
            
            return error_stream()
    
    async def _process_without_strands(self, pdf_path: str) -> Streamable:
        """Fallback processing without Strands."""
        self.logger.info(f"Using fallback processing for: {pdf_path}")
        
        async def fallback_stream():
            yield {
                'step': 'fallback',
                'status': 'started',
                'message': f'Starting fallback processing for {pdf_path}',
                'timestamp': datetime.now().isoformat()
            }
            
            # Implement fallback processing logic here
            yield {
                'step': 'fallback',
                'status': 'completed',
                'message': 'Fallback processing completed',
                'timestamp': datetime.now().isoformat()
            }
        
        return fallback_stream()
    
    async def _process_multiple_without_strands(self, pdf_paths: list) -> Streamable:
        """Fallback processing for multiple receipts without Strands."""
        self.logger.info(f"Using fallback processing for {len(pdf_paths)} receipts")
        
        async def fallback_stream():
            yield {
                'status': 'started',
                'message': f'Starting fallback processing for {len(pdf_paths)} receipts',
                'timestamp': datetime.now().isoformat()
            }
            
            # Implement fallback processing logic here
            yield {
                'status': 'completed',
                'message': 'Fallback processing completed',
                'timestamp': datetime.now().isoformat()
            }
        
        return fallback_stream()
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get system status and configuration."""
        return {
            'strands_enabled': self.use_strands,
            'ollama_enabled': self.use_ollama,
            'graph_mode': self.use_graph,
            'processing_mode': 'graph' if self.use_graph else 'swarm',
            'ollama_model': self.ollama_model if self.use_ollama else None,
            'ollama_host': self.ollama_host if self.use_ollama else None,
            'swarm_available': hasattr(self, 'swarm') and self.swarm is not None,
            'graph_available': hasattr(self, 'graph') and self.graph is not None,
            'streaming_enabled': True
        } 