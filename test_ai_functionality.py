#!/usr/bin/env python3
"""
Test script for AI functionality
Tests complex queries like "Compare the best and second best playmakers in the Premier League"
"""
import os
import sys
import json
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai.enhanced_ai_engine_v2 import EnhancedAIEngineV2
from ai.advanced_nlp_backend import AdvancedQueryProcessor

def test_ai_functionality():
    """Test AI functionality with complex queries."""
    
    # Set API key
    os.environ['GEMINI_API_KEY'] = ''
    
    print("🧪 Testing AI Functionality")
    print("=" * 50)
    
    # Initialize AI engine
    try:
        ai_engine = EnhancedAIEngineV2()
        print(f"✅ AI Engine initialized: {ai_engine.enabled}")
    except Exception as e:
        print(f"❌ Failed to initialize AI Engine: {e}")
        return
    
    # Test queries
    test_queries = [
        "Who are the top 5 goal scorers in the Premier League?",
        "Compare the best and second best playmakers in the Premier League",
        "Show me the top 10 assist makers in La Liga",
        "Who are the best passers in the Bundesliga?",
        "Find players with the most tackles in Serie A"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n🔍 Test {i}: {query}")
        print("-" * 40)
        
        try:
            # Test NLP parsing first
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
                print(f"✅ AI Processing: SUCCESS")
                print(f"📊 Data Points: {len(result.get('data', []))}")
                analysis = result.get('analysis', 'No analysis')
                if isinstance(analysis, str):
                    print(f"🤖 Analysis: {analysis[:100]}...")
                else:
                    print(f"🤖 Analysis: {str(analysis)[:100]}...")
                print(f"📈 Visualization: {result.get('visualization', 'None')}")
            else:
                print(f"❌ AI Processing: FAILED")
                print(f"🚨 Error: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n🎉 AI Functionality Test Complete!")

if __name__ == "__main__":
    test_ai_functionality()
