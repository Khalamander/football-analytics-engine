#!/usr/bin/env python3
"""
Test script for complex AI queries
Specifically tests "Compare the best and second best playmakers in the Premier League"
"""
import os
import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai.enhanced_ai_engine_v2 import EnhancedAIEngineV2
from ai.advanced_nlp_backend import AdvancedQueryProcessor

def test_complex_playmaker_query():
    """Test the specific complex query about playmakers."""
    
    # Set API key
    # Load API key from environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it in your environment")
        return
    os.environ["GEMINI_API_KEY"] = api_key
    
    print("🧪 Testing Complex AI Query: Playmaker Comparison")
    print("=" * 60)
    
    # Initialize AI engine
    try:
        ai_engine = EnhancedAIEngineV2()
        print(f"✅ AI Engine initialized: {ai_engine.enabled}")
    except Exception as e:
        print(f"❌ Failed to initialize AI Engine: {e}")
        return
    
    # Test the specific complex query
    query = "Compare the best and second best playmakers in the Premier League"
    
    print(f"\n🔍 Query: {query}")
    print("-" * 60)
    
    try:
        # Test NLP parsing
        nlp_processor = AdvancedQueryProcessor()
        parsed_intent = nlp_processor.parse_query(query)
        
        print(f"📝 Parsed Intent: {parsed_intent.intent}")
        print(f"🎯 Confidence: {parsed_intent.confidence}")
        print(f"📊 Parameters: {parsed_intent.parameters}")
        print(f"🏷️ Entities: {parsed_intent.entities}")
        print(f"📈 Visualization: {parsed_intent.visualization_type}")
        
        # Test AI processing
        result = ai_engine.process_query(query)
        
        if result.get('success'):
            print(f"\n✅ AI Processing: SUCCESS")
            print(f"📊 Data Points: {len(result.get('data', []))}")
            
            # Show the actual players found
            data = result.get('data', [])
            if data:
                print(f"\n🏆 Top Playmakers Found:")
                for i, player in enumerate(data, 1):
                    name = player.get('player_name', 'Unknown')
                    team = player.get('team_name', 'Unknown')
                    assists = player.get('assists', 0)
                    goals = player.get('goals', 0)
                    print(f"  {i}. {name} ({team}) - {assists} assists, {goals} goals")
            
            # Show AI analysis
            analysis = result.get('analysis', 'No analysis')
            if isinstance(analysis, dict):
                print(f"\n🤖 AI Analysis:")
                print(f"  Analysis: {analysis.get('analysis', 'No analysis')[:200]}...")
                print(f"  Insights: {analysis.get('insights', [])}")
                print(f"  Recommendations: {analysis.get('recommendations', [])}")
            else:
                print(f"\n🤖 AI Analysis: {str(analysis)[:200]}...")
            
            # Show visualization info
            viz = result.get('visualization')
            if viz:
                print(f"\n📈 Visualization: {type(viz).__name__}")
            else:
                print(f"\n📈 Visualization: None")
                
        else:
            print(f"\n❌ AI Processing: FAILED")
            print(f"🚨 Error: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"\n❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"\n🎉 Complex Query Test Complete!")

if __name__ == "__main__":
    test_complex_playmaker_query()
