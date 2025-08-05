"""
Graph-based Orchestrator for OCR Receipt Processing
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional, AsyncGenerator
from datetime import datetime
import os

from agents.graph_agent import ReceiptProcessingGraph
from agents.graph_agents import create_graph_agents
from agents.strands_agents import OptimizedReceiptProcessingGraph
from fallback_orchestrator import FallbackOrchestrator


class GraphReceiptOrchestrator:
    """Graph-based orchestrator for receipt processing."""
    
    def __init__(self, use_enhancement: bool = True, use_ollama: bool = True,
                 ollama_model: str = "llama2"):
        self.use_enhancement = use_enhancement
        self.use_ollama = use_ollama
        self.ollama_model = ollama_model
        self.logger = logging.getLogger("graph_orchestrator")
        
        # Initialize the graph
        self.graph = ReceiptProcessingGraph()
        
        # Create and assign graph agents
        self.agents = create_graph_agents()
        self.graph.assign_agents(self.agents)
        
        # Validate graph structure
        issues = self.graph.validate_graph()
        if issues:
            self.logger.warning(f"Graph validation issues: {issues}")
        
        self.logger.info("Graph orchestrator initialized successfully")
    
    async def process_receipt(self, pdf_path: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Process a single receipt through the graph."""
        self.logger.info(f"Starting graph processing for: {pdf_path}")
        
        try:
            async for update in self.graph.process_receipt(pdf_path, self.use_enhancement):
                # Add orchestrator metadata
                update['orchestrator'] = 'graph'
                update['use_enhancement'] = self.use_enhancement
                update['use_ollama'] = self.use_ollama
                
                yield update
                
        except Exception as e:
            self.logger.error(f"Graph processing failed: {str(e)}")
            yield {
                'status': 'error',
                'error': str(e),
                'orchestrator': 'graph',
                'timestamp': datetime.now().isoformat()
            }
    
    async def process_multiple_receipts(self, pdf_paths: List[str]) -> AsyncGenerator[Dict[str, Any], None]:
        """Process multiple receipts in parallel using the graph."""
        self.logger.info(f"Processing {len(pdf_paths)} receipts with graph")
        
        try:
            yield {
                'status': 'started',
                'message': f'Starting graph processing of {len(pdf_paths)} receipts',
                'total_receipts': len(pdf_paths),
                'orchestrator': 'graph',
                'timestamp': datetime.now().isoformat()
            }
            
            # Process receipts in parallel - we need to handle async generators differently
            results = []
            
            # Process receipts sequentially for now (can be optimized later)
            for i, pdf_path in enumerate(pdf_paths):
                try:
                    result_data = None
                    async for update in self.process_receipt(pdf_path):
                        result_data = update
                        yield {
                            'receipt_index': i,
                            'pdf_path': pdf_path,
                            **update
                        }
                    
                    if result_data:
                        results.append({
                            'pdf_path': pdf_path,
                            'result': result_data
                        })
                
                except Exception as e:
                    results.append({
                        'pdf_path': pdf_path,
                        'error': str(e)
                    })
            
            # Compile final summary
            successful_results = [
                r for r in results 
                if 'result' in r and r['result'].get('status') == 'completed'
            ]
            failed_results = [
                r for r in results 
                if 'error' in r or (r.get('result', {}).get('status') != 'completed')
            ]
            
            yield {
                'status': 'completed',
                'message': f'Graph processing completed: {len(successful_results)} successful, {len(failed_results)} failed',
                'total_receipts': len(pdf_paths),
                'successful': len(successful_results),
                'failed': len(failed_results),
                'successful_results': successful_results,
                'failed_results': failed_results,
                'orchestrator': 'graph',
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Multi-receipt graph processing failed: {str(e)}")
            yield {
                'status': 'error',
                'error': str(e),
                'orchestrator': 'graph',
                'timestamp': datetime.now().isoformat()
            }
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get system status including graph information."""
        status = {
            'orchestrator_type': 'graph',
            'use_enhancement': self.use_enhancement,
            'use_ollama': self.use_ollama,
            'ollama_model': self.ollama_model if self.use_ollama else None,
            'graph_info': self.graph.get_graph_visualization(),
            'agent_count': len(self.agents),
            'agents': {
                agent_id: {
                    'name': agent.name,
                    'type': agent.node_type.value,
                    'requirements': agent.get_requirements(),
                    'outputs': agent.get_outputs()
                }
                for agent_id, agent in self.agents.items()
            }
        }
        
        # Add graph metrics if available
        if self.graph.metrics:
            status['graph_metrics'] = self.graph.metrics
        
        return status
    
    async def get_graph_visualization(self) -> Dict[str, Any]:
        """Get graph visualization data."""
        return self.graph.get_graph_visualization()
    
    async def get_agent_status(self) -> Dict[str, Any]:
        """Get status of all agents in the graph."""
        agent_status = {}
        
        for node_id, node in self.graph.nodes.items():
            agent_status[node_id] = {
                'name': node.name,
                'type': node.node_type.value,
                'status': node.status,
                'processing_time': node.processing_time,
                'error': node.error,
                'dependencies': list(node.dependencies),
                'dependents': list(node.dependents)
            }
        
        return agent_status
    
    async def reset_graph(self):
        """Reset the graph state for new processing."""
        for node in self.graph.nodes.values():
            node.status = "pending"
            node.result = None
            node.error = None
            node.processing_time = 0.0
        
        self.graph.execution_history = []
        self.graph.metrics = {}
        
        self.logger.info("Graph state reset successfully")
    
    async def get_execution_history(self) -> List[Dict[str, Any]]:
        """Get execution history of the graph."""
        return self.graph.execution_history
    
    async def get_processing_metrics(self) -> Dict[str, Any]:
        """Get processing metrics from the graph."""
        return self.graph.metrics


class HybridOrchestrator:
    """Hybrid orchestrator that can switch between graph and traditional processing."""
    
    def __init__(self, use_graph: bool = True, use_enhancement: bool = True,
                 use_ollama: bool = True, ollama_model: str = "llama2"):
        self.use_graph = use_graph
        self.use_enhancement = use_enhancement
        self.use_ollama = use_ollama
        self.ollama_model = ollama_model
        self.logger = logging.getLogger("hybrid_orchestrator")
        
        # Initialize graph orchestrator
        if self.use_graph:
            try:
                self.graph_orchestrator = GraphReceiptOrchestrator(
                    use_enhancement=self.use_enhancement,
                    use_ollama=self.use_ollama,
                    ollama_model=self.ollama_model
                )
                self.logger.info("Graph orchestrator initialized successfully")
            except Exception as e:
                self.logger.error(f"Failed to initialize graph orchestrator: {e}")
                self.use_graph = False
                self.graph_orchestrator = None
        else:
            self.graph_orchestrator = None
        
        # Initialize traditional orchestrator (MCP-based)
        try:
            from mcp_integration import MCPReceiptProcessor
            self.traditional_orchestrator = MCPReceiptProcessor(
                use_mcp=True,
                use_ollama=self.use_ollama,
                ollama_model=self.ollama_model
            )
            self.logger.info("Traditional orchestrator initialized successfully")
        except Exception as e:
            self.logger.error(f"Failed to initialize traditional orchestrator: {e}")
            # Create a fallback orchestrator that uses base agents directly
            self.traditional_orchestrator = FallbackOrchestrator(
                use_ollama=self.use_ollama,
                ollama_model=self.ollama_model
            )
            self.logger.info("Fallback orchestrator initialized")
    
    async def process_receipt(self, pdf_path: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Process receipt using the appropriate orchestrator."""
        if self.use_graph and self.graph_orchestrator:
            self.logger.info("Using graph orchestrator for processing")
            async for update in self.graph_orchestrator.process_receipt(pdf_path):
                yield update
        elif self.traditional_orchestrator:
            self.logger.info("Using traditional orchestrator for processing")
            # Check if the method exists, otherwise use process_receipt
            if hasattr(self.traditional_orchestrator, 'process_receipt_with_mcp'):
                async for update in self.traditional_orchestrator.process_receipt_with_mcp(pdf_path):
                    yield update
            else:
                async for update in self.traditional_orchestrator.process_receipt(pdf_path):
                    yield update
        else:
            yield {
                'status': 'error',
                'error': 'No orchestrator available for processing',
                'timestamp': datetime.now().isoformat()
            }
    
    async def process_multiple_receipts(self, pdf_paths: List[str]) -> AsyncGenerator[Dict[str, Any], None]:
        """Process multiple receipts using the appropriate orchestrator."""
        if self.use_graph and self.graph_orchestrator:
            self.logger.info("Using graph orchestrator for multi-processing")
            async for update in self.graph_orchestrator.process_multiple_receipts(pdf_paths):
                yield update
        elif self.traditional_orchestrator:
            self.logger.info("Using traditional orchestrator for multi-processing")
            # Check if the method exists, otherwise use process_multiple_receipts
            if hasattr(self.traditional_orchestrator, 'process_multiple_receipts'):
                async for update in self.traditional_orchestrator.process_multiple_receipts(pdf_paths):
                    yield update
            else:
                # Fallback to processing receipts one by one
                for pdf_path in pdf_paths:
                    async for update in self.traditional_orchestrator.process_receipt(pdf_path):
                        yield update
        else:
            yield {
                'status': 'error',
                'error': 'No orchestrator available for processing',
                'timestamp': datetime.now().isoformat()
            }
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get system status from both orchestrators."""
        status = {
            'hybrid_mode': True,
            'processing_mode': 'Graph Multi-Agent' if self.use_graph else 'Traditional',
            'orchestrator_type': 'hybrid',
            'use_graph': self.use_graph,
            'use_enhancement': self.use_enhancement,
            'use_ollama': self.use_ollama,
            'ollama_model': self.ollama_model if self.use_ollama else None,
            'mcp_enabled': False,  # We're using graph or fallback
            'mcp_server_url': 'Graph Orchestrator' if self.use_graph else 'Fallback Orchestrator'
        }
        
        # Get graph status if available
        if self.graph_orchestrator:
            try:
                graph_status = await self.graph_orchestrator.get_system_status()
                status['graph_status'] = graph_status
                status['processing_mode'] = 'Graph Multi-Agent'
            except Exception as e:
                status['graph_status'] = {'error': str(e)}
                status['processing_mode'] = 'Fallback'
        
        # Get traditional status if available
        if self.traditional_orchestrator:
            try:
                traditional_status = await self.traditional_orchestrator.get_system_status()
                status['traditional_status'] = traditional_status
                if not self.use_graph:
                    status['processing_mode'] = traditional_status.get('processing_mode', 'Traditional')
            except Exception as e:
                status['traditional_status'] = {'error': str(e)}
        
        return status
    
    def switch_to_graph(self):
        """Switch to graph-based processing."""
        if self.graph_orchestrator:
            self.use_graph = True
            self.logger.info("Switched to graph-based processing")
        else:
            self.logger.error("Graph orchestrator not available")
    
    def switch_to_traditional(self):
        """Switch to traditional processing mode."""
        self.use_graph = False
        self.logger.info("Switched to traditional processing mode")


class OptimizedGraphOrchestrator:
    """Optimized graph orchestrator with StrandsGraph and Swarm integration."""
    
    def __init__(self, use_enhancement: bool = True, use_ollama: bool = True,
                 use_strands: bool = True, ollama_model: str = "llama2"):
        self.use_enhancement = use_enhancement
        self.use_ollama = use_ollama
        self.use_strands = use_strands
        self.ollama_model = ollama_model
        self.logger = logging.getLogger("optimized_graph_orchestrator")
        
        # Initialize the optimized graph
        if self.use_strands:
            try:
                self.graph = OptimizedReceiptProcessingGraph(
                    use_ollama=self.use_ollama,
                    ollama_model=self.ollama_model
                )
                self.logger.info("Initialized optimized StrandsGraph with Swarm")
            except Exception as e:
                self.logger.warning(f"Failed to initialize StrandsGraph: {str(e)}")
                self.use_strands = False
        
        if not self.use_strands:
            # Fallback to traditional graph
            self.graph = ReceiptProcessingGraph()
            self.agents = create_graph_agents()
            self.graph.assign_agents(self.agents)
            self.logger.info("Using traditional graph as fallback")
        
        self.logger.info("Optimized graph orchestrator initialized successfully")
    
    async def process_receipt(self, pdf_path: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Process a single receipt through the optimized graph."""
        self.logger.info(f"Starting optimized processing for: {pdf_path}")
        
        try:
            if self.use_strands:
                # Use StrandsGraph with Swarm processing
                async for update in self.graph.process_receipt_swarm(pdf_path):
                    # Add orchestrator metadata
                    update['orchestrator'] = 'optimized_strands_graph'
                    update['use_enhancement'] = self.use_enhancement
                    update['use_ollama'] = self.use_ollama
                    update['use_strands'] = self.use_strands
                    
                    yield update
            else:
                # Use traditional graph processing
                async for update in self.graph.process_receipt(pdf_path, self.use_enhancement):
                    # Add orchestrator metadata
                    update['orchestrator'] = 'optimized_traditional_graph'
                    update['use_enhancement'] = self.use_enhancement
                    update['use_ollama'] = self.use_ollama
                    update['use_strands'] = self.use_strands
                    
                    yield update
                
        except Exception as e:
            self.logger.error(f"Optimized processing failed: {str(e)}")
            yield {
                'status': 'error',
                'error': str(e),
                'orchestrator': 'optimized_graph',
                'use_strands': self.use_strands,
                'timestamp': datetime.now().isoformat()
            }
    
    async def process_multiple_receipts(self, pdf_paths: List[str]) -> AsyncGenerator[Dict[str, Any], None]:
        """Process multiple receipts with optimized parallel processing."""
        self.logger.info(f"Processing {len(pdf_paths)} receipts with optimized graph")
        
        try:
            yield {
                'status': 'started',
                'message': f'Starting optimized processing of {len(pdf_paths)} receipts',
                'total_receipts': len(pdf_paths),
                'orchestrator': 'optimized_graph',
                'use_strands': self.use_strands,
                'timestamp': datetime.now().isoformat()
            }
            
            # Process receipts with improved parallelization
            if self.use_strands:
                # Use StrandsGraph swarm processing for multiple receipts
                tasks = []
                for i, pdf_path in enumerate(pdf_paths):
                    task = self._process_single_receipt_swarm(i, pdf_path)
                    tasks.append(task)
                
                # Execute all tasks concurrently
                results = await asyncio.gather(*tasks, return_exceptions=True)
                
                for i, result in enumerate(results):
                    if isinstance(result, Exception):
                        yield {
                            'receipt_index': i,
                            'pdf_path': pdf_paths[i],
                            'status': 'error',
                            'error': str(result),
                            'orchestrator': 'optimized_strands_graph',
                            'timestamp': datetime.now().isoformat()
                        }
                    else:
                        # Yield all updates from the result
                        async for update in result:
                            yield {
                                'receipt_index': i,
                                'pdf_path': pdf_paths[i],
                                **update
                            }
            else:
                # Use traditional graph processing
                for i, pdf_path in enumerate(pdf_paths):
                    try:
                        async for update in self.process_receipt(pdf_path):
                            yield {
                                'receipt_index': i,
                                'pdf_path': pdf_path,
                                **update
                            }
                    except Exception as e:
                        yield {
                            'receipt_index': i,
                            'pdf_path': pdf_path,
                            'status': 'error',
                            'error': str(e),
                            'orchestrator': 'optimized_traditional_graph',
                            'timestamp': datetime.now().isoformat()
                        }
            
            yield {
                'status': 'completed',
                'message': f'Optimized processing completed for {len(pdf_paths)} receipts',
                'orchestrator': 'optimized_graph',
                'use_strands': self.use_strands,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Optimized multiple processing failed: {str(e)}")
            yield {
                'status': 'error',
                'error': str(e),
                'orchestrator': 'optimized_graph',
                'timestamp': datetime.now().isoformat()
            }
    
    async def _process_single_receipt_swarm(self, index: int, pdf_path: str) -> AsyncGenerator[Dict[str, Any], None]:
        """Process a single receipt using swarm processing."""
        async for update in self.graph.process_receipt_swarm(pdf_path):
            yield update
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get optimized system status."""
        status = {
            'orchestrator_type': 'OptimizedGraphOrchestrator',
            'use_enhancement': self.use_enhancement,
            'use_ollama': self.use_ollama,
            'use_strands': self.use_strands,
            'ollama_model': self.ollama_model,
            'timestamp': datetime.now().isoformat()
        }
        
        if self.use_strands:
            status['swarm_status'] = self.graph.get_swarm_status()
        else:
            status['graph_status'] = {
                'total_nodes': len(self.graph.nodes),
                'total_edges': len(self.graph.edges),
                'validation_issues': self.graph.validate_graph()
            }
        
        return status
    
    async def get_graph_visualization(self) -> Dict[str, Any]:
        """Get optimized graph visualization."""
        if self.use_strands:
            return {
                'graph_type': 'StrandsGraph',
                'swarm_status': self.graph.get_swarm_status(),
                'processing_phases': self.graph.processing_phases,
                'communication_patterns': self.graph.communication_patterns
            }
        else:
            return self.graph.get_graph_visualization()
    
    async def get_agent_status(self) -> Dict[str, Any]:
        """Get optimized agent status."""
        if self.use_strands:
            return {
                'agents': list(self.graph.agents.keys()),
                'swarm_metrics': self.graph.get_swarm_status(),
                'ollama_enabled': self.graph.ollama_instance is not None
            }
        else:
            return {
                'agents': [agent.name for agent in self.agents.values()],
                'total_agents': len(self.agents)
            }
    
    async def reset_graph(self):
        """Reset the optimized graph."""
        if self.use_strands:
            # Reinitialize StrandsGraph
            self.graph = OptimizedReceiptProcessingGraph(
                use_ollama=self.use_ollama,
                ollama_model=self.ollama_model
            )
        else:
            # Reset traditional graph
            self.graph = ReceiptProcessingGraph()
            self.agents = create_graph_agents()
            self.graph.assign_agents(self.agents)
        
        self.logger.info("Optimized graph reset successfully")
    
    async def get_execution_history(self) -> List[Dict[str, Any]]:
        """Get optimized execution history."""
        if self.use_strands:
            return []  # StrandsGraph doesn't maintain execution history
        else:
            return self.graph.execution_history
    
    async def get_processing_metrics(self) -> Dict[str, Any]:
        """Get optimized processing metrics."""
        if self.use_strands:
            return {
                'swarm_metrics': self.graph.get_swarm_status(),
                'processing_phases': len(self.graph.processing_phases),
                'agent_count': len(self.graph.agents)
            }
        else:
            return self.graph.metrics 