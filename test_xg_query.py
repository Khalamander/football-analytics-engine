#!/usr/bin/env python3
"""
Test script for xG to goals ratio query
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai.enhanced_ai_engine_v2 import EnhancedAIEngineV2
from ai.advanced_nlp_backend import AdvancedQueryProcessor
from core.api_client import api_client

def test_xg_query():
    """Test xG to goals ratio query."""
    
    # Set API key
    # Load API key from environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it in your environment")
        return
    os.environ["GEMINI_API_KEY"] = api_key
    
    print("🧪 Testing xG to Goals Ratio Query")
    print("=" * 50)
    
    # Test direct API call first
    print("🔍 Testing Direct API Call:")
    try:
        api_data = api_client.get_player_stats(limit=10)
        print(f"📊 API returned {len(api_data)} players")
        
        if api_data:
            sample_player = api_data[0]
            print(f"📝 Sample player data:")
            for key, value in sample_player.items():
                if key in ['player_name', 'goals', 'xG', 'shots', 'shots_on_target']:
                    print(f"  {key}: {value}")
    except Exception as e:
        print(f"❌ API call failed: {e}")
    
    print("\n" + "="*50)
    
    # Test AI processing
    try:
        ai_engine = EnhancedAIEngineV2()
        print(f"✅ AI Engine initialized: {ai_engine.enabled}")
    except Exception as e:
        print(f"❌ Failed to initialize AI Engine: {e}")
        return
    
    # Test query
    query = "Find players with the best xG to goals ratio"
    
    print(f"\n🔍 Query: {query}")
    print("-" * 50)
    
    try:
        # Test NLP parsing
        nlp_processor = AdvancedQueryProcessor()
        parsed_intent = nlp_processor.parse_query(query)
        
        print(f"📝 Parsed Intent: {parsed_intent.intent}")
        print(f"🎯 Confidence: {parsed_intent.confidence}")
        print(f"📊 Parameters: {parsed_intent.parameters}")
        
        # Test AI processing
        result = ai_engine.process_query(query)
        
        if result.get('success'):
            print(f"✅ AI Processing: SUCCESS")
            data = result.get('data', [])
            print(f"📊 Data Points: {len(data)}")
            
            # Show sample of players found
            if data:
                print(f"\n🏆 Sample Players Found:")
                for j, player in enumerate(data[:3], 1):
                    name = player.get('player_name', 'Unknown')
                    team = player.get('team_name', 'Unknown')
                    goals = player.get('goals', 0)
                    xg = player.get('xG', 0)
                    shots = player.get('shots', 0)
                    print(f"  {j}. {name} ({team}) - Goals: {goals}, xG: {xg}, Shots: {shots}")
            
            # Show AI analysis summary
            analysis = result.get('analysis')
            if isinstance(analysis, dict) and 'analysis' in analysis:
                print(f"\n🤖 Analysis Summary: {analysis['analysis'][:200]}...")
                
        else:
            print(f"❌ AI Processing: FAILED")
            print(f"🚨 Error: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"\n🎉 xG Query Test Complete!")

if __name__ == "__main__":
    test_xg_query()
