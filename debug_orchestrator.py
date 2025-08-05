"""
Debug script to test orchestrator initialization
"""

import asyncio
import logging
import os

# Set up logging
logging.basicConfig(level=logging.DEBUG)

async def test_orchestrator():
    """Test orchestrator initialization and status."""
    print("🔍 Testing HybridOrchestrator initialization...")
    
    try:
        from graph_orchestrator import HybridOrchestrator
        
        print("✅ Import successful")
        
        # Test initialization
        orchestrator = HybridOrchestrator(
            use_graph=True,
            use_enhancement=True,
            use_ollama=True,
            ollama_model="llama2"
        )
        
        print("✅ Orchestrator created")
        
        # Test system status
        status = await orchestrator.get_system_status()
        print("✅ System status retrieved:")
        print(f"   Hybrid mode: {status.get('hybrid_mode')}")
        print(f"   Use graph: {status.get('use_graph')}")
        print(f"   Use enhancement: {status.get('use_enhancement')}")
        print(f"   Use ollama: {status.get('use_ollama')}")
        
        # Test graph status if available
        if 'graph_status' in status:
            graph_status = status['graph_status']
            print(f"   Graph status: {graph_status.get('orchestrator_type', 'Unknown')}")
            if 'error' in graph_status:
                print(f"   Graph error: {graph_status['error']}")
        
        # Test traditional status if available
        if 'traditional_status' in status:
            traditional_status = status['traditional_status']
            print(f"   Traditional status: {traditional_status.get('processing_mode', 'Unknown')}")
            if 'error' in traditional_status:
                print(f"   Traditional error: {traditional_status['error']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_fallback_orchestrator():
    """Test fallback orchestrator."""
    print("\n🔍 Testing FallbackOrchestrator...")
    
    try:
        from fallback_orchestrator import FallbackOrchestrator
        
        orchestrator = FallbackOrchestrator(use_ollama=True, ollama_model="llama2")
        print("✅ Fallback orchestrator created")
        
        status = await orchestrator.get_system_status()
        print("✅ Fallback status:")
        print(f"   Mode: {status.get('processing_mode')}")
        print(f"   Use ollama: {status.get('use_ollama')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Fallback error: {e}")
        import traceback
        traceback.print_exc()
        return False

async def test_graph_agents():
    """Test graph agents creation."""
    print("\n🔍 Testing Graph Agents...")
    
    try:
        from agents.graph_agents import create_graph_agents
        
        agents = create_graph_agents()
        print(f"✅ Created {len(agents)} graph agents:")
        
        for agent_id, agent in agents.items():
            print(f"   - {agent_id}: {agent.name} ({agent.node_type.value})")
        
        return True
        
    except Exception as e:
        print(f"❌ Graph agents error: {e}")
        import traceback
        traceback.print_exc()
        return False

async def main():
    """Main test function."""
    print("🧪 Debugging Orchestrator Issues")
    print("=" * 50)
    
    # Test 1: Graph Agents
    agents_ok = await test_graph_agents()
    
    # Test 2: Fallback Orchestrator
    fallback_ok = await test_fallback_orchestrator()
    
    # Test 3: Hybrid Orchestrator
    hybrid_ok = await test_orchestrator()
    
    print("\n" + "=" * 50)
    print("📋 Test Results:")
    print(f"   Graph Agents: {'✅ PASS' if agents_ok else '❌ FAIL'}")
    print(f"   Fallback Orchestrator: {'✅ PASS' if fallback_ok else '❌ FAIL'}")
    print(f"   Hybrid Orchestrator: {'✅ PASS' if hybrid_ok else '❌ FAIL'}")
    
    if all([agents_ok, fallback_ok, hybrid_ok]):
        print("\n🎉 All components working! The issue might be in the web interface.")
    else:
        print("\n⚠️  Some components failed. Check the errors above.")

if __name__ == "__main__":
    asyncio.run(main()) 