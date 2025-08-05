"""
Graph Multi-Agent Pattern Implementation for OCR Receipt Processing
"""

import asyncio
import logging
from typing import Dict, Any, List, Optional, Set, Callable, AsyncGenerator
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field
from abc import ABC, abstractmethod


class NodeType(Enum):
    """Types of nodes in the agent graph."""
    SCAN = "scan"
    ANALYZE = "analyze"
    VERIFY = "verify"
    REPORT = "report"
    ENHANCE = "enhance"
    ROUTER = "router"
    AGGREGATOR = "aggregator"
    LANGUAGE_DETECTION = "language_detection"
    TRANSLATION = "translation"
    DISPLAY = "display"
    QUALITY = "quality"
    PARSING = "parsing"


class EdgeType(Enum):
    """Types of edges in the agent graph."""
    SEQUENTIAL = "sequential"
    PARALLEL = "parallel"
    CONDITIONAL = "conditional"
    FALLBACK = "fallback"
    ENHANCEMENT = "enhancement"


@dataclass
class GraphNode:
    """Represents a node in the agent graph."""
    id: str
    name: str
    node_type: NodeType
    agent: Any = None
    config: Dict[str, Any] = field(default_factory=dict)
    dependencies: Set[str] = field(default_factory=set)
    dependents: Set[str] = field(default_factory=set)
    status: str = "pending"
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    processing_time: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GraphEdge:
    """Represents an edge in the agent graph."""
    source: str
    target: str
    edge_type: EdgeType
    condition: Optional[Callable] = None
    weight: float = 1.0
    metadata: Dict[str, Any] = field(default_factory=dict)


class GraphAgent(ABC):
    """Base class for agents that can participate in the graph."""
    
    def __init__(self, name: str, node_type: NodeType):
        self.name = name
        self.node_type = node_type
        self.logger = logging.getLogger(f"graph_agent.{name}")
        
    @abstractmethod
    async def process(self, data: Dict[str, Any], 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process the input data and return results."""
        pass
    
    def can_process(self, data: Dict[str, Any]) -> bool:
        """Check if this agent can process the given data."""
        return True
    
    def get_requirements(self) -> List[str]:
        """Get list of required data fields for this agent."""
        return []
    
    def get_outputs(self) -> List[str]:
        """Get list of output data fields from this agent."""
        return []


class AgentGraph:
    """Graph-based multi-agent system for receipt processing."""
    
    def __init__(self, name: str = "receipt_processing_graph"):
        self.name = name
        self.nodes: Dict[str, GraphNode] = {}
        self.edges: List[GraphEdge] = []
        self.logger = logging.getLogger(f"agent_graph.{name}")
        self.execution_history: List[Dict[str, Any]] = []
        self.metrics: Dict[str, Any] = {}
        
    def add_node(self, node: GraphNode) -> None:
        """Add a node to the graph."""
        self.nodes[node.id] = node
        self.logger.info(f"Added node: {node.id} ({node.node_type.value})")
    
    def add_edge(self, edge: GraphEdge) -> None:
        """Add an edge to the graph."""
        if edge.source not in self.nodes or edge.target not in self.nodes:
            raise ValueError(f"Edge references non-existent nodes: {edge.source} -> {edge.target}")
        
        self.edges.append(edge)
        
        # Update node dependencies
        self.nodes[edge.source].dependents.add(edge.target)
        self.nodes[edge.target].dependencies.add(edge.source)
        
        self.logger.info(f"Added edge: {edge.source} -> {edge.target} ({edge.edge_type.value})")
    
    def get_ready_nodes(self, completed_nodes: Set[str]) -> List[GraphNode]:
        """Get nodes that are ready to execute (all dependencies satisfied)."""
        ready_nodes = []
        
        for node in self.nodes.values():
            if (node.id not in completed_nodes and 
                node.status == "pending" and 
                node.dependencies.issubset(completed_nodes)):
                ready_nodes.append(node)
        
        return ready_nodes
    
    def get_execution_order(self) -> List[List[str]]:
        """Get the execution order for nodes in the graph."""
        execution_order = []
        completed = set()
        
        while len(completed) < len(self.nodes):
            ready_nodes = self.get_ready_nodes(completed)
            if not ready_nodes:
                # Check for cycles
                remaining = set(self.nodes.keys()) - completed
                if remaining:
                    raise ValueError(f"Circular dependency detected in nodes: {remaining}")
                break
            
            # Group nodes by edge type for parallel execution
            parallel_groups = self._group_parallel_nodes(ready_nodes)
            
            for group in parallel_groups:
                execution_order.append([node.id for node in group])
                completed.update(node.id for node in group)
        
        return execution_order
    
    def _group_parallel_nodes(self, ready_nodes: List[GraphNode]) -> List[List[GraphNode]]:
        """Group nodes that can be executed in parallel."""
        if not ready_nodes:
            return []
        
        # For now, group all ready nodes together
        # In a more sophisticated implementation, this could consider edge types
        return [ready_nodes]
    
    async def execute(self, initial_data: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        """Execute the agent graph with streaming updates."""
        self.logger.info(f"Starting graph execution: {self.name}")
        start_time = datetime.now()
        
        # Initialize execution state
        execution_data = initial_data.copy()
        completed_nodes = set()
        failed_nodes = set()
        
        # Get execution order
        try:
            execution_order = self.get_execution_order()
        except ValueError as e:
            yield {
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
            return
        
        # Execute nodes in order
        for level, node_ids in enumerate(execution_order):
            yield {
                'level': level,
                'status': 'starting_level',
                'nodes': node_ids,
                'message': f'Starting execution level {level} with {len(node_ids)} nodes',
                'timestamp': datetime.now().isoformat()
            }
            
            # Execute nodes in parallel at this level
            tasks = []
            for node_id in node_ids:
                node = self.nodes[node_id]
                task = self._execute_node(node, execution_data)
                tasks.append((node_id, task))
            
            # Wait for all nodes at this level to complete
            results = await asyncio.gather(*[task for _, task in tasks], return_exceptions=True)
            
            # Process results
            for i, (node_id, _) in enumerate(tasks):
                node = self.nodes[node_id]
                result = results[i]
                
                if isinstance(result, Exception):
                    node.status = "failed"
                    node.error = str(result)
                    failed_nodes.add(node_id)
                    
                    yield {
                        'node_id': node_id,
                        'status': 'failed',
                        'error': str(result),
                        'timestamp': datetime.now().isoformat()
                    }
                else:
                    node.status = "completed"
                    node.result = result
                    node.processing_time = result.get('processing_time', 0.0)
                    completed_nodes.add(node_id)
                    
                    # Update execution data
                    execution_data.update(result.get('output_data', {}))
                    
                    yield {
                        'node_id': node_id,
                        'status': 'completed',
                        'result': result,
                        'processing_time': node.processing_time,
                        'timestamp': datetime.now().isoformat()
                    }
        
        # Calculate final metrics
        total_time = (datetime.now() - start_time).total_seconds()
        success_rate = len(completed_nodes) / len(self.nodes)
        
        self.metrics = {
            'total_nodes': len(self.nodes),
            'completed_nodes': len(completed_nodes),
            'failed_nodes': len(failed_nodes),
            'success_rate': success_rate,
            'total_execution_time': total_time,
            'execution_order': execution_order
        }
        
        # Final result
        final_result = {
            'status': 'completed' if failed_nodes == 0 else 'partial_success',
            'execution_data': execution_data,
            'metrics': self.metrics,
            'completed_nodes': list(completed_nodes),
            'failed_nodes': list(failed_nodes),
            'timestamp': datetime.now().isoformat()
        }
        
        yield final_result
    
    async def _execute_node(self, node: GraphNode, execution_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a single node in the graph."""
        self.logger.info(f"Executing node: {node.id}")
        node_start_time = datetime.now()
        
        try:
            # Prepare input data for the node
            input_data = self._prepare_node_input(node, execution_data)
            
            # Execute the agent
            if node.agent:
                result = await node.agent.process(input_data, execution_data)
            else:
                # Fallback processing
                result = await self._fallback_processing(node, input_data)
            
            # If result is an async generator, consume it
            if hasattr(result, '__aiter__'):
                last = None
                async for update in result:
                    last = update
                result = last
            
            # Add metadata
            result['node_id'] = node.id
            result['node_type'] = node.node_type.value
            result['processing_time'] = (datetime.now() - node_start_time).total_seconds()
            result['timestamp'] = datetime.now().isoformat()
            
            return result
            
        except Exception as e:
            self.logger.error(f"Node {node.id} execution failed: {str(e)}")
            raise
    
    def _prepare_node_input(self, node: GraphNode, execution_data: Dict[str, Any]) -> Dict[str, Any]:
        """Prepare input data for a node based on its dependencies."""
        input_data = execution_data.copy()
        
        # Add results from dependency nodes
        for dep_id in node.dependencies:
            dep_node = self.nodes[dep_id]
            if dep_node.result:
                input_data[f"{dep_id}_result"] = dep_node.result
        
        # Add node-specific configuration
        input_data.update(node.config)
        
        return input_data
    
    async def _fallback_processing(self, node: GraphNode, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback processing when no agent is assigned to a node."""
        self.logger.warning(f"No agent assigned to node {node.id}, using fallback processing")
        
        # Simple pass-through for now
        return {
            'status': 'completed',
            'output_data': input_data,
            'message': f'Fallback processing completed for {node.id}'
        }
    
    def validate_graph(self) -> List[str]:
        """Validate the graph structure and return any issues."""
        issues = []
        
        # Check for isolated nodes
        for node_id, node in self.nodes.items():
            if not node.dependencies and not node.dependents:
                issues.append(f"Node {node_id} is isolated (no connections)")
        
        # Check for cycles (simplified check)
        # In a full implementation, you'd use a proper cycle detection algorithm
        
        return issues
    
    def get_graph_visualization(self) -> Dict[str, Any]:
        """Get graph structure for visualization."""
        return {
            'nodes': [
                {
                    'id': node.id,
                    'name': node.name,
                    'type': node.node_type.value,
                    'status': node.status
                }
                for node in self.nodes.values()
            ],
            'edges': [
                {
                    'source': edge.source,
                    'target': edge.target,
                    'type': edge.edge_type.value
                }
                for edge in self.edges
            ]
        }


class ReceiptProcessingGraph(AgentGraph):
    """Specialized graph for receipt processing workflow."""
    
    def __init__(self):
        super().__init__("receipt_processing_graph")
        self._build_receipt_processing_graph()
    
    def _build_receipt_processing_graph(self):
        """Build the optimized receipt processing graph structure following Swarm and StrandsGraph principles."""
        # Create nodes
        nodes = [
            GraphNode("scan", "Scan Agent", NodeType.SCAN),
            GraphNode("language_detection", "Language Detection Agent", NodeType.LANGUAGE_DETECTION),
            GraphNode("translation", "Translation Agent", NodeType.TRANSLATION),
            GraphNode("quality", "Quality Agent", NodeType.QUALITY),
            GraphNode("parsing", "Parsing Agent", NodeType.PARSING),
            GraphNode("analyze", "Analyze Agent", NodeType.ANALYZE),
            GraphNode("verify", "Verify Agent", NodeType.VERIFY),
            GraphNode("report", "Reporting Agent", NodeType.REPORT),
            GraphNode("enhance", "Enhancement Agent", NodeType.ENHANCE),
            GraphNode("router", "Router Agent", NodeType.ROUTER),
            GraphNode("aggregator", "Aggregator Agent", NodeType.AGGREGATOR),
            GraphNode("display", "Display Agent", NodeType.DISPLAY)
        ]
        
        # Add nodes to graph
        for node in nodes:
            self.add_node(node)
        
        # Create optimized edges for parallel processing and swarm intelligence
        edges = [
            # Phase 1: Initial Processing (Parallel)
            # Scan triggers multiple parallel processes
            GraphEdge("scan", "language_detection", EdgeType.PARALLEL),
            GraphEdge("scan", "quality", EdgeType.PARALLEL),
            GraphEdge("scan", "parsing", EdgeType.PARALLEL),
            GraphEdge("scan", "router", EdgeType.PARALLEL),
            
            # Phase 2: Language Processing (Sequential after language detection)
            GraphEdge("language_detection", "translation", EdgeType.SEQUENTIAL),
            
            # Phase 3: Analysis Phase (Parallel with multiple inputs)
            # Quality and parsing can run in parallel, then feed into analyze
            GraphEdge("quality", "analyze", EdgeType.SEQUENTIAL),
            GraphEdge("parsing", "analyze", EdgeType.SEQUENTIAL),
            GraphEdge("translation", "analyze", EdgeType.SEQUENTIAL),
            
            # Phase 4: Enhancement and Verification (Parallel)
            # Both can run in parallel after analysis
            GraphEdge("analyze", "enhance", EdgeType.PARALLEL),
            GraphEdge("analyze", "verify", EdgeType.PARALLEL),
            
            # Phase 5: Display and Reporting (Parallel)
            # Display can run independently after analysis
            GraphEdge("analyze", "display", EdgeType.SEQUENTIAL),
            
            # Phase 6: Final Aggregation (Sequential)
            # Report and router feed into aggregator
            GraphEdge("verify", "report", EdgeType.SEQUENTIAL),
            GraphEdge("enhance", "report", EdgeType.SEQUENTIAL),
            GraphEdge("report", "aggregator", EdgeType.SEQUENTIAL),
            GraphEdge("router", "aggregator", EdgeType.SEQUENTIAL),
            
            # Fallback and conditional edges for robustness
            GraphEdge("scan", "analyze", EdgeType.FALLBACK),  # Direct path if other agents fail
            GraphEdge("quality", "verify", EdgeType.CONDITIONAL),  # Quality can directly verify if needed
            GraphEdge("parsing", "verify", EdgeType.CONDITIONAL),  # Parsing can directly verify if needed
        ]
        
        # Add edges to graph
        for edge in edges:
            self.add_edge(edge)
    
    def assign_agents(self, agents: Dict[str, GraphAgent]):
        """Assign agents to graph nodes."""
        for node_id, agent in agents.items():
            if node_id in self.nodes:
                self.nodes[node_id].agent = agent
                self.logger.info(f"Assigned agent {agent.name} to node {node_id}")
            else:
                self.logger.warning(f"Node {node_id} not found in graph")
    
    async def process_receipt(self, pdf_path: str, use_enhancement: bool = True) -> AsyncGenerator[Dict[str, Any], None]:
        """Process a single receipt through the graph."""
        initial_data = {
            'pdf_path': pdf_path,
            'use_enhancement': use_enhancement,
            'timestamp': datetime.now().isoformat()
        }
        
        async for update in self.execute(initial_data):
            yield update 