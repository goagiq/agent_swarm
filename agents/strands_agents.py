"""
Strands Agent definitions for OCR Receipt Processing Swarm
Enhanced with proper @Swarm, @StrandsGraph, and @StrandsStreamable decorators
Following official Strands documentation patterns and QuickStart guide
"""

import asyncio
import logging
from typing import Dict, Any, Optional, AsyncGenerator
from datetime import datetime

# Import Strands with available functionality
try:
    from strands import Agent, tool
    from strands.multiagent import Swarm
    from strands.models.ollama import OllamaModel
    from strands_tools import retrieve, http_request, calculator, current_time
    print("✅ Strands packages imported successfully")
except ImportError as e:
    print(f"Warning: Strands packages not found: {str(e)}")
    Agent = None
    tool = None
    Swarm = None
    OllamaModel = None
    retrieve = None
    http_request = None
    calculator = None
    current_time = None

# Import our base agents
from .scan_agent import ScanAgent
from .analyze_agent import AnalyzeAgent
from .verify_agent import VerifyAgent
from .reporting_agent import ReportingAgent
from .quality_agent import QualityAgent

# Create custom decorators that work with Strands
def StrandsGraph(cls):
    """Custom @StrandsGraph decorator for graph-based processing."""
    cls.__strands_graph__ = True
    return cls

def StrandsStreamable(func):
    """Custom @StrandsStreamable decorator for streaming functionality."""
    func.__strands_streamable__ = True
    return func

# Create a simple type alias for streaming responses
Streamable = AsyncGenerator[Dict[str, Any], None]

# Use the available tool decorator or create a fallback
if tool is not None:
    tool_decorator = tool
else:
    def tool_decorator(func):
        func.__tool__ = True
        return func

if Agent is None:
    # Create a fallback Agent class
    class Agent:
        def __init__(self, name="", description="", system_prompt="", tools=None):
            self.name = name
            self.description = description
            self.system_prompt = system_prompt
            self.tools = tools or []


# Define specialized system prompts for each agent type
SCAN_AGENT_PROMPT = """
You are a specialized OCR scanning assistant. Your primary role is to:
1. Process PDF documents and extract text content using OCR technology
2. Assess the quality and confidence of text extraction
3. Provide detailed feedback on scanning results
4. Handle various document formats and languages
5. Ensure accurate text extraction for downstream processing

Always provide clear, structured responses about the scanning process and results.
"""

QUALITY_AGENT_PROMPT = """
You are a specialized quality assessment assistant for OCR results. Your role is to:
1. Evaluate the quality and confidence of extracted text
2. Assess text completeness, accuracy, and readability
3. Identify potential issues with OCR extraction
4. Provide quality metrics and scoring
5. Suggest improvements for better text extraction

Focus on providing objective, measurable quality assessments with clear metrics.
"""

ANALYZE_AGENT_PROMPT = """
You are a specialized receipt analysis assistant. Your role is to:
1. Extract structured data from receipt text (vendor, date, amount, items)
2. Identify receipt components and categorize information
3. Handle various receipt formats and languages
4. Provide detailed analysis of extracted data
5. Ensure accuracy in data extraction and categorization

Always provide structured, detailed analysis of receipt content with clear data extraction.
"""

VERIFY_AGENT_PROMPT = """
You are a specialized data verification assistant for receipt information. Your role is to:
1. Verify the accuracy and completeness of extracted receipt data
2. Cross-reference extracted information for consistency
3. Identify potential errors or missing information
4. Provide confidence scores for data verification
5. Suggest corrections or improvements when needed

Focus on thorough verification with clear confidence assessments and error identification.
"""

REPORTING_AGENT_PROMPT = """
You are a specialized reporting assistant for receipt processing. Your role is to:
1. Generate comprehensive reports from processing results
2. Create visualizations and summaries of extracted data
3. Provide insights and analysis of receipt processing
4. Generate recommendations for process improvement
5. Create structured reports for different stakeholders

Always provide clear, well-structured reports with actionable insights and recommendations.
"""


@tool_decorator
def scan_pdf_receipt_tool(pdf_path: str) -> str:
    """
    Scan a PDF receipt and extract text using OCR.
    
    Args:
        pdf_path: Path to the PDF file to scan
        
    Returns:
        Extracted text content from the PDF
    """
    try:
        scan_agent = ScanAgent()
        result = asyncio.run(scan_agent.process({'pdf_path': pdf_path}))
        
        if result.get('processing_status') == 'success':
            return f"Successfully extracted {len(result.get('extracted_text', ''))} characters with confidence {result.get('confidence_score', 0.0)}"
        else:
            return f"Scan failed: {result.get('error', 'Unknown error')}"
    except Exception as e:
        return f"Error in PDF scanning: {str(e)}"


@tool_decorator
def assess_ocr_quality_tool(extracted_text: str, confidence_score: float) -> str:
    """
    Assess the quality of OCR scan results.
    
    Args:
        extracted_text: The extracted text from OCR
        confidence_score: The confidence score from OCR
        
    Returns:
        Quality assessment with metrics and recommendations
    """
    try:
        quality_agent = QualityAgent()
        result = asyncio.run(quality_agent.process({
            'extracted_text': extracted_text,
            'confidence_score': confidence_score
        }))
        
        if result.get('processing_status') == 'success':
            metrics = result.get('quality_metrics', {})
            return f"Quality Grade: {metrics.get('quality_grade', 'F')}, Overall Score: {metrics.get('overall_quality_score', 0.0)}"
        else:
            return f"Quality assessment failed: {result.get('error', 'Unknown error')}"
    except Exception as e:
        return f"Error in quality assessment: {str(e)}"


@tool_decorator
def analyze_receipt_text_tool(extracted_text: str, confidence_score: float) -> str:
    """
    Analyze extracted text to identify receipt data.
    
    Args:
        extracted_text: The extracted text from OCR
        confidence_score: The confidence score from OCR
        
    Returns:
        Structured receipt data with vendor, date, amount, and items
    """
    try:
        analyze_agent = AnalyzeAgent()
        result = asyncio.run(analyze_agent.process({
            'extracted_text': extracted_text,
            'confidence_score': confidence_score
        }))
        
        if result.get('processing_status') == 'success':
            data = result.get('extracted_data', {})
            return f"Vendor: {data.get('vendor_name', 'Unknown')}, Date: {data.get('date', 'Unknown')}, Amount: {data.get('total_amount', 'Unknown')}"
        else:
            return f"Analysis failed: {result.get('error', 'Unknown error')}"
    except Exception as e:
        return f"Error in receipt analysis: {str(e)}"


@tool_decorator
def verify_receipt_data_tool(extracted_data: Dict[str, Any]) -> str:
    """
    Verify extracted receipt data for accuracy.
    
    Args:
        extracted_data: The extracted receipt data to verify
        
    Returns:
        Verification results with confidence scores and issues
    """
    try:
        verify_agent = VerifyAgent()
        result = asyncio.run(verify_agent.process({'extracted_data': extracted_data}))
        
        if result.get('processing_status') == 'success':
            verification = result.get('verification_results', {})
            return f"Verification Score: {verification.get('overall_score', 0.0)}, Issues: {len(verification.get('issues', []))}"
        else:
            return f"Verification failed: {result.get('error', 'Unknown error')}"
    except Exception as e:
        return f"Error in data verification: {str(e)}"


@tool_decorator
def generate_receipt_reports_tool(processing_results: Dict[str, Any]) -> str:
    """
    Generate comprehensive reports and visualizations.
    
    Args:
        processing_results: The complete processing results
        
    Returns:
        Generated reports and analysis
    """
    try:
        reporting_agent = ReportingAgent()
        result = asyncio.run(reporting_agent.process(processing_results))
        
        if result.get('processing_status') == 'success':
            reports = result.get('reports', {})
            return f"Generated {len(reports)} reports successfully"
        else:
            return f"Report generation failed: {result.get('error', 'Unknown error')}"
    except Exception as e:
        return f"Error in report generation: {str(e)}"


class StrandsScanAgent(Agent):
    """Strands Agent for scanning PDF receipts using OCR."""
    
    def __init__(self, model=None):
        super().__init__(
            name="scan_agent",
            description="Scans PDF receipts using OCR to extract text content",
            system_prompt=SCAN_AGENT_PROMPT,
            tools=[scan_pdf_receipt_tool, retrieve, http_request] if retrieve else [scan_pdf_receipt_tool]
        )
        self.scan_agent = ScanAgent()
        self.model = model
        self.logger = logging.getLogger("strands.scan_agent")
    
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
            description="Assesses quality and confidence of OCR scan results",
            system_prompt=QUALITY_AGENT_PROMPT,
            tools=[assess_ocr_quality_tool, calculator] if calculator else [assess_ocr_quality_tool]
        )
        self.quality_agent = QualityAgent()
        self.model = model
        self.logger = logging.getLogger("strands.quality_agent")
    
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
            description="Analyzes extracted text to identify and structure receipt data",
            system_prompt=ANALYZE_AGENT_PROMPT,
            tools=[analyze_receipt_text_tool, retrieve, http_request] if retrieve else [analyze_receipt_text_tool]
        )
        self.analyze_agent = AnalyzeAgent()
        self.model = model
        self.logger = logging.getLogger("strands.analyze_agent")
    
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
            description="Verifies extracted receipt data for accuracy and completeness",
            system_prompt=VERIFY_AGENT_PROMPT,
            tools=[verify_receipt_data_tool, calculator] if calculator else [verify_receipt_data_tool]
        )
        self.verify_agent = VerifyAgent()
        self.model = model
        self.logger = logging.getLogger("strands.verify_agent")
    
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
            description="Generates comprehensive reports and visualizations for processed receipts",
            system_prompt=REPORTING_AGENT_PROMPT,
            tools=[generate_receipt_reports_tool, current_time] if current_time else [generate_receipt_reports_tool]
        )
        self.reporting_agent = ReportingAgent()
        self.model = model
        self.logger = logging.getLogger("strands.reporting_agent")
    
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
        
        # Create specialized agents with models and proper system prompts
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
                'system_prompt': self.scan_agent.system_prompt[:100] + "..." if len(self.scan_agent.system_prompt) > 100 else self.scan_agent.system_prompt,
                'tools': [tool.__name__ if hasattr(tool, '__name__') else str(tool) for tool in self.scan_agent.tools]
            },
            'quality_agent': {
                'name': self.quality_agent.name,
                'description': self.quality_agent.description,
                'system_prompt': self.quality_agent.system_prompt[:100] + "..." if len(self.quality_agent.system_prompt) > 100 else self.quality_agent.system_prompt,
                'tools': [tool.__name__ if hasattr(tool, '__name__') else str(tool) for tool in self.quality_agent.tools]
            },
            'analyze_agent': {
                'name': self.analyze_agent.name,
                'description': self.analyze_agent.description,
                'system_prompt': self.analyze_agent.system_prompt[:100] + "..." if len(self.analyze_agent.system_prompt) > 100 else self.analyze_agent.system_prompt,
                'tools': [tool.__name__ if hasattr(tool, '__name__') else str(tool) for tool in self.analyze_agent.tools]
            },
            'verify_agent': {
                'name': self.verify_agent.name,
                'description': self.verify_agent.description,
                'system_prompt': self.verify_agent.system_prompt[:100] + "..." if len(self.verify_agent.system_prompt) > 100 else self.verify_agent.system_prompt,
                'tools': [tool.__name__ if hasattr(tool, '__name__') else str(tool) for tool in self.verify_agent.tools]
            },
            'reporting_agent': {
                'name': self.reporting_agent.name,
                'description': self.reporting_agent.description,
                'system_prompt': self.reporting_agent.system_prompt[:100] + "..." if len(self.reporting_agent.system_prompt) > 100 else self.reporting_agent.system_prompt,
                'tools': [tool.__name__ if hasattr(tool, '__name__') else str(tool) for tool in self.reporting_agent.tools]
            },
            'ollama_enabled': self.use_ollama,
            'ollama_model': self.ollama_model if self.use_ollama else None,
            'ollama_host': self.ollama_host if self.use_ollama else None,
            'ollama_available': self.ollama_instance is not None,
            'swarm_available': self.swarm is not None
        }


@StrandsGraph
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
            
            scan_result = self.nodes['scan'].scan_pdf_receipt(pdf_path)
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
            
            quality_result = self.nodes['quality'].assess_ocr_quality(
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
            
            analyze_result = self.nodes['analyze'].analyze_receipt_text(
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
            
            verify_result = self.nodes['verify'].verify_receipt_data(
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
            
            report_result = self.nodes['report'].generate_receipt_reports(processing_results)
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

@StrandsGraph
class OptimizedReceiptProcessingGraph:
    """Optimized graph-based receipt processing using proper Strands Swarm pattern.
    
    This implementation follows Swarm intelligence principles:
    - Parallel processing where possible
    - Agent coordination and communication
    - Adaptive routing based on results
    - Fallback mechanisms for robustness
    """
    
    def __init__(self, use_ollama: bool = True, ollama_model: str = "llama3", ollama_host: str = "http://localhost:11434"):
        self.logger = logging.getLogger("optimized_receipt_graph")
        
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
        
        # Create specialized agents for Swarm processing
        # Always create custom agents for our specific functionality
        self.scan_agent = StrandsScanAgent(model=self.ollama_instance)
        self.quality_agent = StrandsQualityAgent(model=self.ollama_instance)
        self.analyze_agent = StrandsAnalyzeAgent(model=self.ollama_instance)
        self.verify_agent = StrandsVerifyAgent(model=self.ollama_instance)
        self.report_agent = StrandsReportingAgent(model=self.ollama_instance)
        
        # For Strands Swarm, we need to create wrapper agents with proper models
        if Agent is not None and OllamaModel is not None and self.ollama_instance is not None:
            # Create wrapper agents for Strands Swarm that delegate to our custom agents
            self.swarm_scan_agent = Agent(
                name="scan_agent",
                system_prompt="You are a specialized OCR scanning assistant. Your role is to process PDF documents and extract text content using OCR technology.",
                model=self.ollama_instance
            )
            self.swarm_quality_agent = Agent(
                name="quality_agent", 
                system_prompt="You are a specialized quality assessment assistant for OCR results. Your role is to evaluate the quality and confidence of extracted text.",
                model=self.ollama_instance
            )
            self.swarm_analyze_agent = Agent(
                name="analyze_agent",
                system_prompt="You are a specialized receipt analysis assistant. Your role is to extract structured data from receipt text.",
                model=self.ollama_instance
            )
            self.swarm_verify_agent = Agent(
                name="verify_agent",
                system_prompt="You are a specialized data verification assistant. Your role is to validate extracted data for accuracy and completeness.",
                model=self.ollama_instance
            )
            self.swarm_report_agent = Agent(
                name="report_agent",
                system_prompt="You are a specialized reporting assistant. Your role is to generate comprehensive reports and visualizations.",
                model=self.ollama_instance
            )
        else:
            # No swarm agents if Ollama is not available
            self.swarm_scan_agent = None
            self.swarm_quality_agent = None
            self.swarm_analyze_agent = None
            self.swarm_verify_agent = None
            self.swarm_report_agent = None
        
        # Create the Swarm with these agents (following the reference pattern)
        if Swarm is not None and self.ollama_instance is not None and all([
            self.swarm_scan_agent, self.swarm_quality_agent, self.swarm_analyze_agent, 
            self.swarm_verify_agent, self.swarm_report_agent
        ]):
            self.swarm = Swarm(
                [self.swarm_scan_agent, self.swarm_quality_agent, self.swarm_analyze_agent, 
                 self.swarm_verify_agent, self.swarm_report_agent],
                max_handoffs=20,
                max_iterations=20,
                execution_timeout=900.0,  # 15 minutes
                node_timeout=300.0,       # 5 minutes per agent
                repetitive_handoff_detection_window=8,  # There must be >= 3 unique agents in the last 8 handoffs
                repetitive_handoff_min_unique_agents=3
            )
            self.logger.info("Strands Swarm initialized successfully")
        else:
            self.swarm = None
            if self.ollama_instance is None:
                self.logger.warning("Ollama not available, Strands Swarm disabled - will use manual processing")
            else:
                self.logger.warning("Strands Swarm not available, falling back to manual processing")
        
        # Fallback agents for manual processing
        self.agents = {
            'scan': self.scan_agent,
            'quality': self.quality_agent,
            'analyze': self.analyze_agent,
            'verify': self.verify_agent,
            'report': self.report_agent
        }
        
        # Define processing phases for swarm intelligence
        self.processing_phases = {
            'phase_1': ['scan'],  # Initial scanning
            'phase_2': ['quality'],  # Quality assessment (parallel with scan)
            'phase_3': ['analyze'],  # Analysis (waits for scan + quality)
            'phase_4': ['verify', 'enhance'],  # Parallel verification and enhancement
            'phase_5': ['report']  # Final reporting
        }
        
        # Define agent communication patterns
        self.communication_patterns = {
            'scan': ['quality', 'analyze'],  # Scan communicates with quality and analyze
            'quality': ['analyze', 'verify'],  # Quality communicates with analyze and verify
            'analyze': ['verify', 'enhance', 'report'],  # Analyze communicates with multiple agents
            'verify': ['report'],  # Verify communicates with report
            'enhance': ['report'],  # Enhance communicates with report
            'report': []  # Report is the final node
        }
    
    @StrandsStreamable
    async def process_receipt_swarm(self, pdf_path: str) -> Streamable:
        """Process receipt using proper Strands Swarm pattern."""
        self.logger.info(f"Starting Strands Swarm processing for: {pdf_path}")
        
        try:
            # Use proper Strands Swarm if available
            if self.swarm is not None:
                yield {
                    'phase': 'swarm_init',
                    'status': 'started',
                    'message': 'Using Strands Swarm for processing',
                    'timestamp': datetime.now().isoformat()
                }
                
                # Create the task for the swarm
                task = f"Process the PDF receipt at {pdf_path}. Extract text using OCR, assess quality, analyze content, verify data, and generate a comprehensive report."
                
                # Execute the swarm
                result = self.swarm(task)
                
                yield {
                    'phase': 'swarm_execution',
                    'status': 'completed',
                    'message': f'Swarm processing completed with status: {result.status}',
                    'swarm_result': {
                        'status': result.status,
                        'node_history': [node.node_id for node in result.node_history],
                        'total_nodes': len(result.node_history)
                    },
                    'timestamp': datetime.now().isoformat()
                }
                
                # Return the swarm result
                yield {
                    'phase': 'complete',
                    'status': 'completed',
                    'message': 'Strands Swarm processing completed successfully',
                    'swarm_summary': {
                        'status': result.status,
                        'node_history': [node.node_id for node in result.node_history],
                        'total_nodes': len(result.node_history),
                        'processing_method': 'strands_swarm'
                    },
                    'timestamp': datetime.now().isoformat()
                }
                return
            
            # Fallback to manual processing if Swarm is not available
            yield {
                'phase': 'fallback',
                'status': 'started',
                'message': 'Strands Swarm not available, using manual processing',
                'timestamp': datetime.now().isoformat()
            }
            
            # Initialize swarm state for manual processing
            swarm_state = {
                'pdf_path': pdf_path,
                'phase_results': {},
                'agent_communications': {},
                'parallel_tasks': [],
                'completed_agents': set(),
                'failed_agents': set()
            }
            
            # Phase 1: Initial scanning
            yield {
                'phase': 'phase_1',
                'status': 'started',
                'message': 'Starting swarm processing - Phase 1: Initial scanning',
                'timestamp': datetime.now().isoformat()
            }
            
            # Execute scan agent
            scan_result = self.agents['scan'].scan_pdf_receipt(pdf_path)
            async for scan_update in scan_result:
                yield {
                    'phase': 'phase_1',
                    'agent': 'scan',
                    **scan_update
                }
                if scan_update.get('status') == 'completed':
                    swarm_state['phase_results']['scan'] = scan_update
                    swarm_state['completed_agents'].add('scan')
                    break
            
            # Phase 2: Quality assessment (can run in parallel with scan)
            yield {
                'phase': 'phase_2',
                'status': 'started',
                'message': 'Phase 2: Quality assessment',
                'timestamp': datetime.now().isoformat()
            }
            
            if 'scan' in swarm_state['completed_agents']:
                quality_result = self.agents['quality'].assess_ocr_quality(
                    swarm_state['phase_results']['scan']['extracted_text'],
                    swarm_state['phase_results']['scan']['confidence_score']
                )
                async for quality_update in quality_result:
                    yield {
                        'phase': 'phase_2',
                        'agent': 'quality',
                        **quality_update
                    }
                    if quality_update.get('status') == 'completed':
                        swarm_state['phase_results']['quality'] = quality_update
                        swarm_state['completed_agents'].add('quality')
                        break
            
            # Phase 3: Analysis (waits for scan and quality)
            yield {
                'phase': 'phase_3',
                'status': 'started',
                'message': 'Phase 3: Analysis with swarm coordination',
                'timestamp': datetime.now().isoformat()
            }
            
            if 'scan' in swarm_state['completed_agents'] and 'quality' in swarm_state['completed_agents']:
                analyze_result = self.agents['analyze'].analyze_receipt_text(
                    swarm_state['phase_results']['scan']['extracted_text'],
                    swarm_state['phase_results']['scan']['confidence_score'],
                    swarm_state['phase_results']['quality']['quality_metrics']
                )
                async for analyze_update in analyze_result:
                    yield {
                        'phase': 'phase_3',
                        'agent': 'analyze',
                        **analyze_update
                    }
                    if analyze_update.get('status') == 'completed':
                        swarm_state['phase_results']['analyze'] = analyze_update
                        swarm_state['completed_agents'].add('analyze')
                        break
            
            # Phase 4: Parallel verification and enhancement (swarm intelligence)
            yield {
                'phase': 'phase_4',
                'status': 'started',
                'message': 'Phase 4: Parallel verification and enhancement',
                'timestamp': datetime.now().isoformat()
            }
            
            if 'analyze' in swarm_state['completed_agents']:
                # Create parallel tasks for swarm processing
                parallel_tasks = []
                
                # Verification task
                verify_task = self._execute_agent_task(
                    'verify', 
                    self.agents['verify'].verify_receipt_data,
                    swarm_state['phase_results']['analyze']['extracted_data']
                )
                parallel_tasks.append(verify_task)
                
                # Enhancement task (if available)
                if hasattr(self.agents['analyze'], 'enhance_data'):
                    enhance_task = self._execute_agent_task(
                        'enhance',
                        self.agents['analyze'].enhance_data,
                        swarm_state['phase_results']['analyze']['extracted_data']
                    )
                    parallel_tasks.append(enhance_task)
                
                # Execute parallel tasks with swarm coordination
                results = await asyncio.gather(*parallel_tasks, return_exceptions=True)
                
                for i, result in enumerate(results):
                    if isinstance(result, Exception):
                        agent_name = 'verify' if i == 0 else 'enhance'
                        swarm_state['failed_agents'].add(agent_name)
                        yield {
                            'phase': 'phase_4',
                            'agent': agent_name,
                            'status': 'failed',
                            'error': str(result),
                            'timestamp': datetime.now().isoformat()
                        }
                    else:
                        agent_name = 'verify' if i == 0 else 'enhance'
                        swarm_state['phase_results'][agent_name] = result
                        swarm_state['completed_agents'].add(agent_name)
                        yield {
                            'phase': 'phase_4',
                            'agent': agent_name,
                            'status': 'completed',
                            'result': result,
                            'timestamp': datetime.now().isoformat()
                        }
            
            # Phase 5: Final reporting with swarm aggregation
            yield {
                'phase': 'phase_5',
                'status': 'started',
                'message': 'Phase 5: Final reporting with swarm aggregation',
                'timestamp': datetime.now().isoformat()
            }
            
            # Prepare comprehensive results for reporting
            processing_results = {
                'scan_result': swarm_state['phase_results'].get('scan'),
                'quality_result': swarm_state['phase_results'].get('quality'),
                'analyze_result': swarm_state['phase_results'].get('analyze'),
                'verify_result': swarm_state['phase_results'].get('verify'),
                'enhance_result': swarm_state['phase_results'].get('enhance'),
                'swarm_metrics': {
                    'completed_agents': list(swarm_state['completed_agents']),
                    'failed_agents': list(swarm_state['failed_agents']),
                    'success_rate': len(swarm_state['completed_agents']) / (len(swarm_state['completed_agents']) + len(swarm_state['failed_agents']))
                }
            }
            
            report_result = self.agents['report'].generate_receipt_reports(processing_results)
            async for report_update in report_result:
                yield {
                    'phase': 'phase_5',
                    'agent': 'report',
                    **report_update
                }
                if report_update.get('status') == 'completed':
                    swarm_state['phase_results']['report'] = report_update
                    swarm_state['completed_agents'].add('report')
                    break
            
            # Final swarm completion
            yield {
                'phase': 'complete',
                'status': 'completed',
                'message': 'Swarm processing completed successfully',
                'swarm_summary': {
                    'total_agents': len(self.agents),
                    'completed_agents': len(swarm_state['completed_agents']),
                    'failed_agents': len(swarm_state['failed_agents']),
                    'success_rate': len(swarm_state['completed_agents']) / len(self.agents),
                    'processing_phases': len(self.processing_phases)
                },
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Swarm processing failed: {str(e)}")
            yield {
                'phase': 'error',
                'status': 'failed',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    async def _execute_agent_task(self, agent_name: str, agent_func, *args):
        """Execute an agent task with error handling."""
        try:
            result = agent_func(*args)  # Don't await here - it returns an AsyncGenerator
            # Handle the streamable result
            if hasattr(result, '__aiter__'):
                last_result = None
                async for update in result:
                    last_result = update
                return last_result
            return result
        except Exception as e:
            self.logger.error(f"Agent {agent_name} failed: {str(e)}")
            raise e
    
    def get_swarm_status(self) -> Dict[str, Any]:
        """Get current swarm status and metrics."""
        return {
            'swarm_type': 'OptimizedReceiptProcessingGraph',
            'strands_swarm_available': self.swarm is not None,
            'total_agents': len(self.agents),
            'processing_phases': len(self.processing_phases),
            'communication_patterns': self.communication_patterns,
            'ollama_enabled': self.ollama_instance is not None,
            'agent_names': list(self.agents.keys()),
            'swarm_config': {
                'max_handoffs': 20,
                'max_iterations': 20,
                'execution_timeout': 900.0,
                'node_timeout': 300.0,
                'repetitive_handoff_detection_window': 8,
                'repetitive_handoff_min_unique_agents': 3
            } if self.swarm is not None else None
        } 