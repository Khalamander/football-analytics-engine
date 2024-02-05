#!/usr/bin/env python3
"""
Test AI functionality in the overhauled system
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_ai_queries():
    """Test AI queries with the overhauled system."""
    
    # Load API key from environment or config
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it in your environment or .env file")
        print("   Example: export GEMINI_API_KEY=your_api_key_here")
        print("   Or create a .env file with: GEMINI_API_KEY=your_api_key_here")
        return
    
    print("🤖 Testing AI Queries in Overhauled System")
    print("=" * 60)
    
    try:
        from ai.self_sufficient_ai_engine import SelfSufficientAIEngine
        
        ai_engine = SelfSufficientAIEngine()
        print(f"✅ AI Engine initialized: {ai_engine.enabled}")
        
        # Test queries
        test_queries = [
            "Who are the top 5 goal scorers in the Premier League?",
            "Find players with the best xG to goals ratio",
            "Show me young midfielders under 25 in La Liga",
            "Compare the best and second best playmakers in the Premier League"
        ]
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n🔍 Test Query {i}: {query}")
            print("-" * 50)
            
            try:
                result = ai_engine.process_query(query)
                
                if result.get('success'):
                    print("✅ Query successful!")
                    
                    # Show data
                    data = result.get('data', [])
                    print(f"📊 Data points: {len(data)}")
                    
                    if data:
                        print("🏆 Sample results:")
                        for j, player in enumerate(data[:3], 1):
                            name = player.get('player_name', 'Unknown')
                            team = player.get('team_name', 'Unknown')
                            goals = player.get('goals', 0)
                            assists = player.get('assists', 0)
                            print(f"  {j}. {name} ({team}) - {goals} goals, {assists} assists")
                    
                    # Show analysis
                    analysis = result.get('analysis', {})
                    if isinstance(analysis, dict):
                        print(f"🤖 Analysis: {analysis.get('analysis', '')[:100]}...")
                        print(f"💡 Insights: {len(analysis.get('insights', []))} insights")
                        print(f"🎯 Recommendations: {len(analysis.get('recommendations', []))} recommendations")
                    
                    # Show visualization
                    viz = result.get('visualization')
                    if viz:
                        print("📈 Visualization: Created successfully")
                    else:
                        print("⚠️ Visualization: None")
                    
                else:
                    print(f"❌ Query failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"❌ Query test failed: {e}")
                import traceback
                traceback.print_exc()
    
    except Exception as e:
        print(f"❌ AI Engine test failed: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"\n🎉 AI Test Complete!")
    print("=" * 60)

if __name__ == "__main__":
    test_ai_queries()
