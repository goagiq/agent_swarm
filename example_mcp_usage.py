"""
Example usage of MCP Integration for OCR Receipt Processing
This demonstrates the streamable-http MCP client pattern
"""

import asyncio
import logging
from mcp_integration import MCPReceiptProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def example_single_receipt_processing():
    """Example of processing a single receipt with MCP integration."""
    print("=== Single Receipt Processing Example ===")
    
    # Initialize MCP processor
    processor = MCPReceiptProcessor(
        mcp_server_url="http://localhost:8000/mcp",
        use_mcp=True,
        use_ollama=True,
        ollama_model="llama2"
    )
    
    # Get system status
    status = await processor.get_system_status()
    print(f"System Status: {status}")
    
    # Process a receipt
    pdf_path = "uploads/1.pdf"  # Example path
    
    print(f"\nProcessing receipt: {pdf_path}")
    async for update in processor.process_receipt_with_mcp(pdf_path):
        print(f"Update: {update}")
        
        # Stop when processing is complete
        if update.get('step') == 'complete' and update.get('status') == 'completed':
            print("Processing completed successfully!")
            break
        elif update.get('status') == 'failed':
            print(f"Processing failed: {update.get('error')}")
            break


async def example_multiple_receipts_processing():
    """Example of processing multiple receipts with MCP integration."""
    print("\n=== Multiple Receipts Processing Example ===")
    
    # Initialize MCP processor
    processor = MCPReceiptProcessor(
        mcp_server_url="http://localhost:8000/mcp",
        use_mcp=True,
        use_ollama=True,
        ollama_model="llama2"
    )
    
    # Process multiple receipts
    pdf_paths = ["uploads/1.pdf", "uploads/2.pdf"]  # Example paths
    
    print(f"Processing {len(pdf_paths)} receipts")
    async for update in processor.process_multiple_receipts(pdf_paths):
        print(f"Update: {update}")
        
        # Stop when processing is complete
        if update.get('status') == 'completed':
            print("All receipts processed!")
            print(f"Successful: {update.get('successful')}")
            print(f"Failed: {update.get('failed')}")
            break
        elif update.get('status') == 'error':
            print(f"Processing failed: {update.get('error')}")
            break


async def example_mcp_tools_inspection():
    """Example of inspecting available MCP tools."""
    print("\n=== MCP Tools Inspection Example ===")
    
    # Initialize MCP processor
    processor = MCPReceiptProcessor(
        mcp_server_url="http://localhost:8000/mcp",
        use_mcp=True
    )
    
    # Get available tools
    tools = await processor.get_mcp_tools()
    if tools:
        print(f"Available MCP tools ({len(tools)}):")
        for tool in tools:
            print(f"  - {tool.get('name', 'Unknown')}: {tool.get('description', 'No description')}")
    else:
        print("No MCP tools available or MCP server not accessible")


async def example_fallback_processing():
    """Example of fallback processing when MCP is not available."""
    print("\n=== Fallback Processing Example ===")
    
    # Initialize processor with MCP disabled
    processor = MCPReceiptProcessor(
        mcp_server_url="http://localhost:8000/mcp",
        use_mcp=False,  # Disable MCP to force fallback
        use_ollama=True,
        ollama_model="llama2"
    )
    
    # Get system status
    status = await processor.get_system_status()
    print(f"System Status: {status}")
    
    # Process a receipt (will use fallback)
    pdf_path = "uploads/1.pdf"
    
    print(f"\nProcessing receipt with fallback: {pdf_path}")
    async for update in processor.process_receipt_with_mcp(pdf_path):
        print(f"Update: {update}")
        
        # Stop when processing is complete
        if update.get('step') == 'complete' and update.get('status') == 'completed':
            print("Fallback processing completed successfully!")
            break
        elif update.get('status') == 'failed':
            print(f"Fallback processing failed: {update.get('error')}")
            break


async def main():
    """Main example function."""
    print("MCP Integration Examples for OCR Receipt Processing")
    print("=" * 50)
    
    try:
        # Example 1: Single receipt processing
        await example_single_receipt_processing()
        
        # Example 2: Multiple receipts processing
        await example_multiple_receipts_processing()
        
        # Example 3: MCP tools inspection
        await example_mcp_tools_inspection()
        
        # Example 4: Fallback processing
        await example_fallback_processing()
        
    except Exception as e:
        logger.error(f"Example failed: {e}")
        print(f"Error: {e}")


if __name__ == "__main__":
    asyncio.run(main()) 