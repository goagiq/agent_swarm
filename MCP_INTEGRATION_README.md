# MCP Integration for OCR Receipt Processing

This project has been refactored to use the Model Context Protocol (MCP) with streamable-http client, following the pattern shown in the example code.

## Overview

The MCP integration allows the OCR receipt processing system to leverage external tools and services through the Model Context Protocol. This provides a more modular and extensible architecture.

## Architecture

### Core Components

1. **MCPReceiptProcessor** (`mcp_integration.py`)
   - Main processor that integrates MCP with the existing OCR pipeline
   - Handles MCP client initialization and tool discovery
   - Provides fallback to base agents when MCP is unavailable

2. **MCP Client Integration**
   - Uses `streamablehttp_client` from `mcp.client.streamable_http`
   - Integrates with Strands agents via `MCPClient`
   - Supports tool discovery and execution

3. **Fallback System**
   - Graceful degradation when MCP server is unavailable
   - Uses existing base agents (ScanAgent, AnalyzeAgent, etc.)
   - Maintains full functionality even without MCP

## Installation

### Prerequisites

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

2. Ensure you have access to an MCP server (optional, fallback will be used if not available)

### Environment Variables

Configure the following environment variables:

```bash
# MCP Configuration
USE_MCP=true
MCP_SERVER_URL=http://localhost:8000/mcp

# Ollama Configuration (optional)
USE_OLLAMA=true
OLLAMA_MODEL=llama2
```

## Usage

### Basic Usage

```python
from mcp_integration import MCPReceiptProcessor

# Initialize processor
processor = MCPReceiptProcessor(
    mcp_server_url="http://localhost:8000/mcp",
    use_mcp=True,
    use_ollama=True,
    ollama_model="llama2"
)

# Process a single receipt
async for update in processor.process_receipt_with_mcp("path/to/receipt.pdf"):
    print(f"Update: {update}")
```

### MCP Tools Discovery

```python
# Get available MCP tools
tools = await processor.get_mcp_tools()
if tools:
    print(f"Available tools: {len(tools)}")
    for tool in tools:
        print(f"  - {tool.get('name')}: {tool.get('description')}")
```

### System Status

```python
# Get system status including MCP availability
status = await processor.get_system_status()
print(f"MCP Enabled: {status['mcp_enabled']}")
print(f"MCP Server: {status['mcp_server_url']}")
print(f"Processing Mode: {status['processing_mode']}")
```

## MCP Integration Pattern

The integration follows this pattern:

```python
from mcp.client.streamable_http import streamablehttp_client
from strands import Agent
from strands.tools.mcp.mcp_client import MCPClient

# Create MCP client
mcp_client = MCPClient(lambda: streamablehttp_client("http://localhost:8000/mcp"))

# Create agent with MCP tools
with mcp_client:
    tools = mcp_client.list_tools_sync()
    agent = Agent(tools=tools)
```

## Processing Modes

### 1. MCP Mode (Primary)
- Uses MCP server for tool discovery and execution
- Leverages external tools and services
- Provides enhanced capabilities through MCP tools

### 2. Fallback Mode (Secondary)
- Uses base agents when MCP is unavailable
- Maintains full OCR functionality
- Graceful degradation ensures system reliability

## API Endpoints

The FastAPI application has been updated to use the MCP integration:

- `POST /upload` - Upload and process receipts using MCP or fallback
- `GET /status` - Get system status including MCP availability
- `GET /receipts` - Get list of processed receipts
- `GET /reports` - Get generated reports

## Example Usage

See `example_mcp_usage.py` for comprehensive examples:

1. **Single Receipt Processing**
   ```python
   await example_single_receipt_processing()
   ```

2. **Multiple Receipts Processing**
   ```python
   await example_multiple_receipts_processing()
   ```

3. **MCP Tools Inspection**
   ```python
   await example_mcp_tools_inspection()
   ```

4. **Fallback Processing**
   ```python
   await example_fallback_processing()
   ```

## Configuration

### MCP Server Setup

1. **Local Development**
   ```bash
   # Start your MCP server on localhost:8000
   # The system will automatically connect
   ```

2. **Remote Server**
   ```bash
   export MCP_SERVER_URL="https://your-mcp-server.com/mcp"
   ```

### Environment Configuration

Create a `.env` file:

```env
# MCP Configuration
USE_MCP=true
MCP_SERVER_URL=http://localhost:8000/mcp

# Ollama Configuration
USE_OLLAMA=true
OLLAMA_MODEL=llama2

# Database Configuration
DATABASE_PATH=receipts.db
UPLOADS_DIR=uploads
```

## Error Handling

The system includes comprehensive error handling:

1. **MCP Connection Failures**
   - Automatic fallback to base agents
   - Logging of connection issues
   - Graceful degradation

2. **Tool Execution Errors**
   - Individual tool failure handling
   - Partial result preservation
   - Detailed error reporting

3. **Processing Failures**
   - Step-by-step error tracking
   - Result preservation for successful steps
   - Comprehensive error messages

## Monitoring and Logging

### System Status

The system provides detailed status information:

```python
status = await processor.get_system_status()
# Returns:
{
    'mcp_enabled': True,
    'mcp_server_url': 'http://localhost:8000/mcp',
    'mcp_status': {
        'connected': True,
        'tools_available': 5,
        'tools': [...]
    },
    'ollama_enabled': True,
    'ollama_model': 'llama2',
    'processing_mode': 'mcp'
}
```

### Logging

The system uses structured logging:

```python
import logging
logging.basicConfig(level=logging.INFO)

# MCP-specific logs
logger = logging.getLogger("mcp_processor")
```

## Troubleshooting

### Common Issues

1. **MCP Server Not Available**
   - Check server URL and connectivity
   - Verify MCP server is running
   - Check firewall settings

2. **Tool Discovery Failures**
   - Verify MCP server implements required tools
   - Check authentication if required
   - Review server logs

3. **Processing Failures**
   - Check input file format and accessibility
   - Verify OCR dependencies are installed
   - Review error logs for specific issues

### Debug Mode

Enable debug logging:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Future Enhancements

1. **Additional MCP Tools**
   - Enhanced OCR capabilities
   - Advanced data extraction
   - Machine learning models

2. **Tool Composition**
   - Dynamic tool chaining
   - Conditional tool execution
   - Result aggregation

3. **Performance Optimization**
   - Parallel tool execution
   - Caching mechanisms
   - Resource optimization

## Contributing

When adding new MCP tools or capabilities:

1. Follow the existing pattern in `mcp_integration.py`
2. Add comprehensive error handling
3. Include fallback mechanisms
4. Update documentation and examples
5. Add appropriate tests

## License

This project maintains the same license as the original OCR system. 