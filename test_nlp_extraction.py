#!/usr/bin/env python3
"""
Test NLP extraction for league names
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_nlp_extraction():
    """Test NLP extraction for various queries."""
    
    print("🧪 Testing NLP Extraction")
    print("=" * 50)
    
    try:
        from ai.advanced_nlp_backend import AdvancedQueryProcessor
        
        nlp_processor = AdvancedQueryProcessor()
        
        test_queries = [
            "Show me young forwards under 23 in La Liga",
            "Who are the best midfielders in the Premier League?",
            "Find players with the best xG to goals ratio in Serie A",
            "Compare the best and second best playmakers in the Premier League"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Query: {query}")
            print("-" * 40)
            
            parsed_intent = nlp_processor.parse_query(query)
            
            print(f"Intent: {parsed_intent.intent}")
            print(f"Confidence: {parsed_intent.confidence}")
            print(f"Parameters: {parsed_intent.parameters}")
            print(f"Advanced Metrics: {parsed_intent.advanced_metrics}")
            
            # Check if league was extracted
            if 'league' in parsed_intent.parameters:
                print(f"✅ League extracted: {parsed_intent.parameters['league']}")
            else:
                print("❌ No league extracted")
    
    except Exception as e:
        print(f"❌ NLP test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_nlp_extraction()
