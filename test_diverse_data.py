#!/usr/bin/env python3
"""
Test diverse data fetching after fixing the API
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_diverse_data():
    """Test diverse data fetching."""
    
    print("🧪 Testing Diverse Data Fetching")
    print("=" * 50)
    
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
        
        # Test queries that should return diverse data
        test_queries = [
            "Show me 10 players from the Premier League",
            "Show me 5 players from La Liga",
            "Show me 5 players from Serie A"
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
                        # Show teams represented
                        teams = set()
                        leagues = set()
                        for player in data:
                            teams.add(player.get('team_name', 'Unknown'))
                            leagues.add(player.get('league_name', 'Unknown'))
                        
                        print(f"📊 Teams represented: {len(teams)} teams")
                        print(f"🏟️ Teams: {', '.join(list(teams)[:8])}")
                        print(f"🌍 Leagues: {', '.join(leagues)}")
                        
                        # Show sample players
                        print("🏆 Sample players:")
                        for i, player in enumerate(data[:5], 1):
                            name = player.get('player_name', 'Unknown')
                            team = player.get('team_name', 'Unknown')
                            league = player.get('league_name', 'Unknown')
                            goals = player.get('goals', 0)
                            assists = player.get('assists', 0)
                            print(f"  {i}. {name} ({team}, {league}) - {goals} goals, {assists} assists")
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
    test_diverse_data()
