#!/usr/bin/env python3
"""
Test league-specific data fetching
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_league_data():
    """Test data fetching for different leagues."""
    
    print("🧪 Testing League-Specific Data Fetching")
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
        print(f"✅ AI Engine initialized: {ai_engine.enabled}")
        
        # Test league ID mapping
        print(f"\n🔍 Testing League ID Mapping:")
        print(f"Premier League: {ai_engine._get_league_id('Premier League')}")
        print(f"La Liga: {ai_engine._get_league_id('La Liga')}")
        print(f"Bundesliga: {ai_engine._get_league_id('Bundesliga')}")
        print(f"Serie A: {ai_engine._get_league_id('Serie A')}")
        print(f"Ligue 1: {ai_engine._get_league_id('Ligue 1')}")
        
        # Test data fetching for different leagues
        test_queries = [
            "Show me 3 players from La Liga",
            "Show me 3 players from the Premier League",
            "Show me 3 players from Serie A"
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
                        print("🏆 Players found:")
                        for i, player in enumerate(data[:3], 1):
                            name = player.get('player_name', 'Unknown')
                            team = player.get('team_name', 'Unknown')
                            league = player.get('league_name', 'Unknown')
                            print(f"  {i}. {name} ({team}) - {league}")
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
    test_league_data()
