#!/usr/bin/env python3
"""
Test script for dynamic API queries based on query parameters
Tests queries like "best midfielders under 25"
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai.enhanced_ai_engine_v2 import EnhancedAIEngineV2
from ai.advanced_nlp_backend import AdvancedQueryProcessor

def test_dynamic_queries():
    """Test dynamic API queries with specific parameters."""
    
    # Set API key
    # Load API key from environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it in your environment")
        return
    os.environ["GEMINI_API_KEY"] = api_key
    
    print("🧪 Testing Dynamic API Queries")
    print("=" * 50)
    
    # Initialize AI engine
    try:
        ai_engine = EnhancedAIEngineV2()
        print(f"✅ AI Engine initialized: {ai_engine.enabled}")
    except Exception as e:
        print(f"❌ Failed to initialize AI Engine: {e}")
        return
    
    # Test queries with specific parameters
    test_queries = [
        "Who are the best midfielders under 25 in the Premier League?",
        "Show me young forwards under 23 in La Liga",
        "Find the top 5 defenders over 30 in Serie A",
        "Who are the best players aged 25-30 in the Bundesliga?",
        "Compare the best and second best midfielders under 25 in the Premier League"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 Test {i}: {query}")
        print("-" * 50)
        
        try:
            # Test NLP parsing first
            nlp_processor = AdvancedQueryProcessor()
            parsed_intent = nlp_processor.parse_query(query)
            
            print(f"📝 Parsed Intent: {parsed_intent.intent}")
            print(f"🎯 Confidence: {parsed_intent.confidence}")
            print(f"📊 Parameters: {parsed_intent.parameters}")
            print(f"🏷️ Entities: {parsed_intent.entities}")
            
            # Check if age and position parameters were extracted correctly
            params = parsed_intent.parameters
            if 'max_age' in params:
                print(f"✅ Age filter detected: under {params['max_age'] + 1}")
            if 'min_age' in params:
                print(f"✅ Age filter detected: over {params['min_age'] - 1}")
            if 'position' in params:
                print(f"✅ Position filter detected: {params['position']}")
            if 'league' in params:
                print(f"✅ League filter detected: {params['league']}")
            
            # Test AI processing
            result = ai_engine.process_query(query)
            
            if result.get('success'):
                print(f"✅ AI Processing: SUCCESS")
                data = result.get('data', [])
                print(f"📊 Data Points: {len(data)}")
                
                # Show sample of players found
                if data:
                    print(f"\n🏆 Sample Players Found:")
                    for j, player in enumerate(data[:3], 1):  # Show first 3
                        name = player.get('player_name', 'Unknown')
                        team = player.get('team_name', 'Unknown')
                        age = player.get('age', 'Unknown')
                        position = player.get('position', 'Unknown')
                        print(f"  {j}. {name} ({team}) - Age: {age}, Position: {position}")
                
                # Show AI analysis summary
                analysis = result.get('analysis')
                if isinstance(analysis, dict) and 'analysis' in analysis:
                    print(f"\n🤖 Analysis Summary: {analysis['analysis'][:150]}...")
                
            else:
                print(f"❌ AI Processing: FAILED")
                print(f"🚨 Error: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n🎉 Dynamic Query Test Complete!")

if __name__ == "__main__":
    test_dynamic_queries()
