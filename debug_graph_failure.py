#!/usr/bin/env python3
"""
Debug script to identify graph orchestrator failures
"""

import asyncio
import logging
import traceback
from graph_orchestrator import GraphReceiptOrchestrator

async def debug_graph_failure():
    """Debug the graph orchestrator failure."""
    # Set up logging
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    try:
        print("Creating graph orchestrator...")
        orchestrator = GraphReceiptOrchestrator()
        print("Graph orchestrator created successfully")
        
        print("Processing french.pdf...")
        async for result in orchestrator.process_receipt('uploads/french.pdf'):
            print(f"Result: {result}")
            
    except Exception as e:
        print(f"Error: {e}")
        print("Traceback:")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(debug_graph_failure()) 