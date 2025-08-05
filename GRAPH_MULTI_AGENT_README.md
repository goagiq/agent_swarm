# Graph Multi-Agent Pattern for OCR Receipt Processing

This document describes the implementation of a **Graph Multi-Agent Pattern** for the OCR receipt processing system, providing a sophisticated, scalable, and flexible architecture for multi-agent coordination with **Strands** integration for AI-enhanced processing.

## 🎯 Recent Updates

### ✅ **Quality Agent Integration**
- **Added**: Comprehensive OCR quality assessment with confidence metrics
- **Features**: Text quality, content analysis, structural assessment, receipt-specific validation
- **Integration**: Seamlessly integrated into the graph workflow
- **Robustness**: Graceful handling of empty text and edge cases

### ✅ **Strands Integration**
- **Implemented**: Full Strands library integration following QuickStart patterns
- **Features**: `@Swarm`, `@StrandsGraph`, `@StrandsStreamable` decorators
- **Agents**: Specialized system prompts and tool integration for each agent
- **Ollama**: Direct integration with local LLMs for enhanced processing

## 🏗️ Architecture Overview

The Graph Multi-Agent Pattern transforms the traditional linear processing pipeline into a dynamic, graph-based workflow where agents are nodes and their relationships are edges. This enables:

- **Parallel Processing**: Multiple agents can execute simultaneously
- **Conditional Routing**: Dynamic decision-making based on processing results
- **Enhanced Monitoring**: Real-time visibility into agent states and dependencies
- **Scalability**: Easy addition of new agents and processing paths
- **Fault Tolerance**: Graceful handling of agent failures

## 📊 Graph Structure

### Node Types

The system defines several node types that represent different processing stages:

```python
class NodeType(Enum):
    SCAN = "scan"                    # OCR text extraction
    QUALITY = "quality"              # OCR quality assessment
    ANALYZE = "analyze"              # Data extraction and structuring
    VERIFY = "verify"                # Data validation
    REPORT = "report"                # Report generation
    ENHANCE = "enhance"              # AI-powered improvements
    ROUTER = "router"                # Conditional routing
    AGGREGATOR = "aggregator"        # Result compilation
    LANGUAGE_DETECTION = "language_detection"  # Language detection
    TRANSLATION = "translation"      # Text translation
    DISPLAY = "display"              # Formatted display
```

### Edge Types

Edges define how agents interact and data flows:

```python
class EdgeType(Enum):
    SEQUENTIAL = "sequential"    # One-after-another execution
    PARALLEL = "parallel"        # Simultaneous execution
    CONDITIONAL = "conditional"  # Decision-based routing
    FALLBACK = "fallback"        # Error handling paths
    ENHANCEMENT = "enhancement"  # Optional improvements
```

### Default Graph Structure

```
┌─────────┐    ┌──────────┐    ┌─────────┐    ┌─────────┐
│  SCAN   │───▶│LANG DETECT│──▶│TRANSLATE│──▶│ ANALYZE │
└─────────┘    └──────────┘    └─────────┘    └─────────┘
     │                                         │
     │                                         ▼
     │                                   ┌─────────┐
     │                                   │ DISPLAY │
     │                                   └─────────┘
     │                                         │
     │                                         ▼
     │    ┌─────────┐    ┌─────────┐    ┌─────────┐
     └───▶│ ROUTER  │───▶│AGGREGATOR│◀──│ REPORT  │
          └─────────┘    └─────────┘    └─────────┘
     │
     ▼
┌─────────┐
│ QUALITY │
└─────────┘
     │
     ▼
┌─────────┐
│ ENHANCE │
└─────────┘
```

## 🚀 Key Features

### 1. Dynamic Execution Order

The graph automatically determines the optimal execution order based on dependencies:

```python
# Get execution order
execution_order = graph.get_execution_order()
# Returns: [['scan'], ['analyze', 'enhance', 'router'], ['verify'], ['report'], ['aggregator']]
```

### 2. Parallel Processing

Agents at the same level can execute in parallel:

```python
# Level 1: scan
# Level 2: analyze, enhance, router (parallel)
# Level 3: verify
# Level 4: report
# Level 5: aggregator
```

### 3. Conditional Routing

The router agent makes intelligent decisions based on processing results:

```python
routing_decisions = {
    'use_enhancement': confidence_score < 0.8,
    'require_manual_review': confidence_score < 0.6,
    'priority_level': 'high' if confidence_score > 0.9 else 'normal',
    'processing_path': 'standard'
}
```

### 4. Real-time Monitoring

Track agent states and processing metrics in real-time:

```python
agent_status = await orchestrator.get_agent_status()
# Returns detailed status for each agent
```

## 🔧 Implementation Details

### Graph Agent Base Class

All agents inherit from `GraphAgent`:

```python
class GraphAgent(ABC):
    def __init__(self, name: str, node_type: NodeType):
        self.name = name
        self.node_type = node_type
    
    @abstractmethod
    async def process(self, data: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        pass
    
    def get_requirements(self) -> List[str]:
        """Get required data fields."""
        return []
    
    def get_outputs(self) -> List[str]:
        """Get output data fields."""
        return []
```

### Graph Execution Engine

The `AgentGraph` class manages execution:

```python
class AgentGraph:
    def __init__(self, name: str = "receipt_processing_graph"):
        self.nodes: Dict[str, GraphNode] = {}
        self.edges: List[GraphEdge] = []
        self.execution_history: List[Dict[str, Any]] = []
        self.metrics: Dict[str, Any] = {}
    
    async def execute(self, initial_data: Dict[str, Any]) -> AsyncGenerator[Dict[str, Any], None]:
        # Execute nodes in dependency order with parallel processing
        pass
```

### Orchestrator Integration

The `GraphReceiptOrchestrator` provides a high-level interface:

```python
class GraphReceiptOrchestrator:
    def __init__(self, use_enhancement: bool = True, use_ollama: bool = True):
        self.graph = ReceiptProcessingGraph()
        self.agents = create_graph_agents()
        self.graph.assign_agents(self.agents)
    
    async def process_receipt(self, pdf_path: str) -> AsyncGenerator[Dict[str, Any], None]:
        # Process receipt through the graph
        pass
```

## 🛠️ Usage Examples

### Basic Usage

```python
from graph_orchestrator import GraphReceiptOrchestrator

# Create orchestrator
orchestrator = GraphReceiptOrchestrator(
    use_enhancement=True,
    use_ollama=False
)

# Process a receipt
async for update in orchestrator.process_receipt("receipt.pdf"):
    print(f"Update: {update}")
```

### Hybrid Orchestrator

Switch between graph and traditional processing:

```python
from graph_orchestrator import HybridOrchestrator

# Create hybrid orchestrator
orchestrator = HybridOrchestrator(
    use_graph=True,
    use_enhancement=True,
    use_ollama=True
)

# Switch to traditional processing if needed
orchestrator.switch_to_traditional()

# Switch back to graph processing
orchestrator.switch_to_graph()
```

### Custom Graph Configuration

```python
from agents.graph_agent import AgentGraph, GraphNode, GraphEdge, NodeType, EdgeType

# Create custom graph
graph = AgentGraph("custom_receipt_graph")

# Add nodes
scan_node = GraphNode("scan", "Scan Agent", NodeType.SCAN)
analyze_node = GraphNode("analyze", "Analyze Agent", NodeType.ANALYZE)
graph.add_node(scan_node)
graph.add_node(analyze_node)

# Add edges
edge = GraphEdge("scan", "analyze", EdgeType.SEQUENTIAL)
graph.add_edge(edge)

# Validate graph
issues = graph.validate_graph()
if not issues:
    print("Graph is valid!")
```

## 📈 Monitoring and Metrics

### Real-time Status

```python
# Get system status
status = await orchestrator.get_system_status()
print(f"Orchestrator: {status['orchestrator_type']}")
print(f"Agent count: {status['agent_count']}")

# Get agent status
agent_status = await orchestrator.get_agent_status()
for agent_id, status in agent_status.items():
    print(f"{agent_id}: {status['status']} ({status['type']})")
```

### Processing Metrics

```python
# Get processing metrics
metrics = await orchestrator.get_processing_metrics()
print(f"Success rate: {metrics.get('success_rate', 0):.2%}")
print(f"Total execution time: {metrics.get('total_execution_time', 0):.2f}s")
```

### Graph Visualization

```python
# Get graph structure
viz = await orchestrator.get_graph_visualization()
print(f"Nodes: {len(viz['nodes'])}")
print(f"Edges: {len(viz['edges'])}")

for node in viz['nodes']:
    print(f"Node: {node['id']} ({node['type']})")
```

## 🔄 Configuration

### Environment Variables

```bash
# Enable/disable graph processing
USE_GRAPH=true

# Enable/disable enhancement
USE_ENHANCEMENT=true

# Enable/disable Ollama integration
USE_OLLAMA=true

# Ollama model
OLLAMA_MODEL=llama2
```

### Configuration File

```python
# config.py
GRAPH_CONFIG = {
    'use_enhancement': True,
    'use_ollama': True,
    'ollama_model': 'llama2',
    'parallel_execution': True,
    'max_retries': 3,
    'timeout': 30.0
}
```

## 🧪 Testing

### Run Graph Tests

```bash
python test_graph_system.py
```

### Test Individual Components

```python
# Test graph creation
graph = ReceiptProcessingGraph()
issues = graph.validate_graph()
print(f"Validation issues: {issues}")

# Test agent creation
agents = create_graph_agents()
print(f"Created {len(agents)} agents")

# Test orchestrator
orchestrator = GraphReceiptOrchestrator()
status = await orchestrator.get_system_status()
print(f"Status: {status}")
```

## 🔍 Advanced Features

### Quality Agent Implementation

The Quality Agent is a specialized node that assesses OCR scan quality and provides comprehensive metrics:

#### Quality Assessment Features
- **Confidence Analysis**: Evaluates OCR confidence scores with quality levels
- **Text Quality Assessment**: Detects OCR noise, readability issues, and formatting problems
- **Content Analysis**: Checks for receipt-specific elements (amounts, dates, vendor info, items)
- **Structural Analysis**: Assesses text structure consistency and formatting
- **Receipt-Specific Metrics**: Evaluates completeness of receipt data

#### Quality Scoring System
```python
# Quality thresholds
quality_thresholds = {
    'excellent': 0.9,
    'good': 0.7,
    'fair': 0.5,
    'poor': 0.3
}

# Quality grades
if score >= 0.9: grade = 'A'
elif score >= 0.7: grade = 'B'
elif score >= 0.5: grade = 'C'
elif score >= 0.3: grade = 'D'
else: grade = 'F'
```

#### Example Quality Agent Output
```python
{
    'quality_metrics': {
        'overall_quality_score': 0.840,
        'quality_grade': 'B',
        'confidence_analysis': {
            'confidence_level': 'Excellent',
            'score_percentage': 95.0,
            'is_acceptable': True
        },
        'text_quality': {
            'noise_level': 0.200,
            'readability_score': 0.850,
            'issues': []
        },
        'content_analysis': {
            'content_coverage': 75.0,
            'missing_elements': ['vendor information']
        },
        'recommendations': [
            'Missing key receipt elements: vendor information'
        ]
    }
}
```

#### Integration with Analysis Agent
The Quality Agent provides quality information to the Analysis Agent:

```python
# Analysis Agent receives quality metrics
analysis_input = {
    'extracted_text': scan_result['extracted_text'],
    'confidence_score': scan_result['confidence_score'],
    'quality_metrics': quality_result['quality_metrics'],
    'quality_grade': quality_result['quality_grade'],
    'overall_quality_score': quality_result['overall_quality_score']
}
```

### Custom Agents

Create custom graph agents:

```python
class CustomAgent(GraphAgent):
    def __init__(self):
        super().__init__("custom_agent", NodeType.ENHANCE)
    
    async def process(self, data: Dict[str, Any], context: Dict[str, Any] = None) -> Dict[str, Any]:
        # Custom processing logic
        return {
            'status': 'completed',
            'output_data': {'custom_result': 'processed'},
            'message': 'Custom processing completed'
        }
    
    def get_requirements(self) -> List[str]:
        return ['input_data']
    
    def get_outputs(self) -> List[str]:
        return ['custom_result']
```

### Dynamic Graph Modification

Modify the graph at runtime:

```python
# Add new node
new_node = GraphNode("custom", "Custom Agent", NodeType.ENHANCE)
graph.add_node(new_node)

# Add new edge
new_edge = GraphEdge("analyze", "custom", EdgeType.PARALLEL)
graph.add_edge(new_edge)

# Revalidate
issues = graph.validate_graph()
```

### Error Handling

The graph provides robust error handling:

```python
# Nodes can fail gracefully
if node.status == "failed":
    # Handle failure
    fallback_result = await handle_failure(node)
    
# Graph continues with remaining nodes
successful_nodes = [n for n in graph.nodes.values() if n.status == "completed"]
```

## 📊 Performance Benefits

### Parallel Processing

- **Traditional**: Sequential execution (A → B → C → D)
- **Graph**: Parallel execution where possible (A → [B,C] → D)

### Scalability

- Easy addition of new agents
- Dynamic routing based on conditions
- Load balancing across parallel paths

### Monitoring

- Real-time agent status
- Processing metrics
- Execution history
- Performance analytics

## 🔮 Future Enhancements

### Planned Features

1. **Visual Graph Editor**: Web-based interface for graph design
2. **Machine Learning Integration**: Dynamic agent selection based on data patterns
3. **Distributed Processing**: Multi-node graph execution
4. **Advanced Routing**: AI-powered decision making
5. **Graph Optimization**: Automatic performance tuning

### Extension Points

- Custom node types
- Custom edge types
- Custom routing logic
- Custom monitoring
- Custom metrics

## 📚 References

- **Multi-Agent Systems**: Coordination and cooperation patterns
- **Graph Theory**: Dependency management and execution ordering
- **Workflow Engines**: Process orchestration and state management
- **Event-Driven Architecture**: Asynchronous processing and real-time updates

---

**Version**: 1.0.0  
**Last Updated**: December 2024  
**Status**: Production Ready 