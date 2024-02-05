#!/usr/bin/env python3
"""
Test complex league-specific queries
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_complex_queries():
    """Test complex league-specific queries."""
    
    print("🧪 Testing Complex League-Specific Queries")
    print("=" * 60)
    
    try:
        from ai.self_sufficient_ai_engine import SelfSufficientAIEngine
        
        # Set API key
        # Load API key from environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it in your environment")
        return
    os.environ["GEMINI_API_KEY"] = api_key
        
        ai_engine = SelfSufficientAIEngine()
        
        # Test complex queries
        test_queries = [
            "Show me young forwards under 23 in La Liga",
            "Who are the best midfielders in the Premier League?",
            "Find players with the best xG to goals ratio in Serie A",
            "Compare the best and second best playmakers in the Premier League"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Query: {query}")
            print("-" * 50)
            
            try:
                result = ai_engine.process_query(query)
                
                if result.get('success'):
                    data = result.get('data', [])
                    print(f"✅ Success: {len(data)} players found")
                    
                    if data:
                        print("🏆 Sample players:")
                        for i, player in enumerate(data[:3], 1):
                            name = player.get('player_name', 'Unknown')
                            team = player.get('team_name', 'Unknown')
                            league = player.get('league_name', 'Unknown')
                            age = player.get('age', 'Unknown')
                            position = player.get('position', 'Unknown')
                            goals = player.get('goals', 0)
                            assists = player.get('assists', 0)
                            print(f"  {i}. {name} ({team}, {league}) - {position}, Age: {age}, Goals: {goals}, Assists: {assists}")
                        
                        # Check if we're getting diverse teams
                        teams = set(player.get('team_name', 'Unknown') for player in data)
                        print(f"📊 Teams represented: {len(teams)} teams")
                        print(f"🏟️ Teams: {', '.join(list(teams)[:5])}")
                        
                    else:
                        print("❌ No players returned")
                else:
                    print(f"❌ Failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"❌ Query failed: {e}")
    
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_complex_queries()
