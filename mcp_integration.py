"""
MCP Integration for OCR Receipt Processing using Streamable HTTP
"""

import asyncio
import logging
from typing import Dict, Any, Optional, AsyncGenerator
from datetime import datetime

# Import MCP client and Strands
try:
    from mcp.client.streamable_http import streamablehttp_client
    from strands import Agent
    from strands.tools.mcp.mcp_client import MCPClient
except ImportError as e:
    print(f"Warning: MCP or Strands packages not available: {e}")
    streamablehttp_client = None
    Agent = None
    MCPClient = None

# Import our base agents for fallback
from agents.scan_agent import ScanAgent
from agents.analyze_agent import AnalyzeAgent
from agents.verify_agent import VerifyAgent
from agents.reporting_agent import ReportingAgent


class MCPReceiptProcessor:
    """MCP-based receipt processor using streamable-http client."""
    
    def __init__(self, mcp_server_url: str = "http://localhost:8000/mcp",
                 use_mcp: bool = True, use_ollama: bool = True,
                 ollama_model: str = "llama2"):
        self.mcp_server_url = mcp_server_url
        self.use_mcp = use_mcp and streamablehttp_client is not None
        self.use_ollama = use_ollama
        self.ollama_model = ollama_model
        self.logger = logging.getLogger("mcp_processor")
        
        # Initialize MCP client if available
        if self.use_mcp:
            try:
                self.mcp_client = MCPClient(
                    lambda: streamablehttp_client(self.mcp_server_url)
                )
                self.logger.info(
                    f"MCP client initialized with server: {self.mcp_server_url}"
                )
            except Exception as e:
                self.logger.error(f"Failed to initialize MCP client: {e}")
                self.use_mcp = False
                self.mcp_client = None
        else:
            self.mcp_client = None
        
        # Initialize fallback agents
        self.scan_agent = ScanAgent()
        self.analyze_agent = AnalyzeAgent()
        self.verify_agent = VerifyAgent()
        self.reporting_agent = ReportingAgent()
    
    async def get_mcp_tools(self) -> Optional[list]:
        """Get available tools from MCP server."""
        if not self.use_mcp or not self.mcp_client:
            return None
        
        try:
            # Try to use async context manager if supported
            if hasattr(self.mcp_client, '__aenter__') and hasattr(self.mcp_client, '__aexit__'):
                async with self.mcp_client:
                    tools = await self.mcp_client.list_tools_sync()
                    self.logger.info(
                        f"Retrieved {len(tools)} tools from MCP server"
                    )
                    return tools
            else:
                # Fallback for clients that don't support async context manager
                tools = await self.mcp_client.list_tools_sync()
                self.logger.info(
                    f"Retrieved {len(tools)} tools from MCP server"
                )
                return tools
        except Exception as e:
            self.logger.error(f"Failed to get MCP tools: {e}")
            return None
    
    async def create_mcp_agent(self) -> Optional[Agent]:
        """Create a Strands agent with MCP tools."""
        if not self.use_mcp or not self.mcp_client:
            return None
        
        try:
            tools = await self.get_mcp_tools()
            if not tools:
                return None
            
            # Try to use async context manager if supported
            if hasattr(self.mcp_client, '__aenter__') and hasattr(self.mcp_client, '__aexit__'):
                async with self.mcp_client:
                    agent = Agent(tools=tools)
                    self.logger.info("Created Strands agent with MCP tools")
                    return agent
            else:
                # Fallback for clients that don't support async context manager
                agent = Agent(tools=tools)
                self.logger.info("Created Strands agent with MCP tools")
                return agent
        except Exception as e:
            self.logger.error(f"Failed to create MCP agent: {e}")
            return None
    
    async def process_receipt_with_mcp(self, pdf_path: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Process receipt using MCP-enabled agent."""
        if not self.use_mcp:
            # Fallback to base agents
            async for update in self._process_with_fallback(pdf_path):
                yield update
            return
        
        try:
            agent = await self.create_mcp_agent()
            if not agent:
                self.logger.warning("MCP agent creation failed, falling back to base agents")
                async for update in self._process_with_fallback(pdf_path):
                    yield update
                return
            
            # Process with MCP agent
            # Try to use async context manager if supported
            if hasattr(self.mcp_client, '__aenter__') and hasattr(self.mcp_client, '__aexit__'):
                async with self.mcp_client:
                    yield {
                        'step': 'mcp_init',
                        'status': 'started',
                        'message': 'Initializing MCP agent for processing',
                        'timestamp': datetime.now().isoformat()
                    }
                    
                    # Use MCP tools for processing
                    result = await self._execute_mcp_processing(agent, pdf_path)
                    
                    yield {
                        'step': 'mcp_complete',
                        'status': 'completed',
                        'message': 'MCP processing completed',
                        'result': result,
                        'processing_mode': 'mcp',
                        'timestamp': datetime.now().isoformat()
                    }
            else:
                # Fallback for clients that don't support async context manager
                yield {
                    'step': 'mcp_init',
                    'status': 'started',
                    'message': 'Initializing MCP agent for processing',
                    'timestamp': datetime.now().isoformat()
                }
                
                # Use MCP tools for processing
                result = await self._execute_mcp_processing(agent, pdf_path)
                
                yield {
                    'step': 'mcp_complete',
                    'status': 'completed',
                    'message': 'MCP processing completed',
                    'result': result,
                    'processing_mode': 'mcp',
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"MCP processing failed: {e}")
            yield {
                'step': 'error',
                'status': 'failed',
                'error': str(e),
                'processing_mode': 'mcp',
                'timestamp': datetime.now().isoformat()
            }
    
    async def _execute_mcp_processing(self, agent: Agent, pdf_path: str) -> Dict[str, Any]:
        """Execute processing using MCP tools."""
        # This is a placeholder for the actual MCP tool execution
        # The specific tools and their usage would depend on what's available from the MCP server
        
        # For now, we'll simulate MCP processing by using the base agents
        # but wrapped in MCP context
        result = {
            'pdf_path': pdf_path,
            'processing_mode': 'mcp',
            'steps': []
        }
        
        # Step 1: Scan
        scan_result = await self.scan_agent.process({'pdf_path': pdf_path})
        result['steps'].append({
            'step': 'scan',
            'result': scan_result
        })
        
        if scan_result.get('processing_status') != 'success':
            raise Exception(f"Scan failed: {scan_result.get('error')}")
        
        # Step 2: Analyze
        analyze_result = await self.analyze_agent.process(scan_result)
        result['steps'].append({
            'step': 'analyze',
            'result': analyze_result
        })
        
        if analyze_result.get('processing_status') != 'success':
            raise Exception(f"Analysis failed: {analyze_result.get('error')}")
        
        # Step 3: Verify
        verify_result = await self.verify_agent.process(analyze_result)
        result['steps'].append({
            'step': 'verify',
            'result': verify_result
        })
        
        if verify_result.get('processing_status') != 'success':
            raise Exception(f"Verification failed: {verify_result.get('error')}")
        
        # Step 4: Report
        processing_results = {
            'scan_result': scan_result,
            'analyze_result': analyze_result,
            'verify_result': verify_result
        }
        
        report_result = await self.reporting_agent.process(processing_results)
        result['steps'].append({
            'step': 'report',
            'result': report_result
        })
        
        result['processing_status'] = 'success'
        return result
    
    async def _process_with_fallback(self, pdf_path: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Fallback processing using base agents."""
        self.logger.info(f"Using fallback processing for: {pdf_path}")
        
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
    
    async def process_multiple_receipts(self, pdf_paths: list) -> AsyncGenerator[Dict[str, Any], None]:
        """Process multiple receipts using MCP or fallback."""
        self.logger.info(f"Processing {len(pdf_paths)} receipts")
        
        try:
            yield {
                'status': 'started',
                'message': f'Starting processing of {len(pdf_paths)} receipts',
                'total_receipts': len(pdf_paths),
                'processing_mode': 'mcp' if self.use_mcp else 'fallback',
                'timestamp': datetime.now().isoformat()
            }
            
            # Process receipts in parallel
            tasks = [self.process_receipt_with_mcp(pdf_path) for pdf_path in pdf_paths]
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
                'processing_mode': 'mcp' if self.use_mcp else 'fallback',
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Multi-receipt processing failed: {str(e)}")
            yield {
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get system status including MCP availability."""
        status = {
            'mcp_enabled': self.use_mcp,
            'mcp_server_url': self.mcp_server_url if self.use_mcp else None,
            'ollama_enabled': self.use_ollama,
            'ollama_model': self.ollama_model if self.use_ollama else None,
            'processing_mode': 'mcp' if self.use_mcp else 'fallback'
        }
        
        # Test MCP connection if enabled
        if self.use_mcp:
            try:
                tools = await self.get_mcp_tools()
                status['mcp_status'] = {
                    'connected': True,
                    'tools_available': len(tools) if tools else 0,
                    'tools': tools if tools else []
                }
            except Exception as e:
                status['mcp_status'] = {
                    'connected': False,
                    'error': str(e)
                }
        
        return status 