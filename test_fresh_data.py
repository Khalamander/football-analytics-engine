#!/usr/bin/env python3
"""
Test fresh data fetching to verify the system is working correctly
"""
import os
import sys
import requests
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_fresh_data():
    """Test fresh data fetching."""
    
    print("🧪 Testing Fresh Data Fetching")
    print("=" * 50)
    
    # Wait for API to be ready
    print("⏳ Waiting for API to be ready...")
    for i in range(10):
        try:
            response = requests.get("http://localhost:8000/health", timeout=5)
            if response.status_code == 200:
                print("✅ API is ready!")
                break
        except:
            pass
        time.sleep(2)
        print(f"   Attempt {i+1}/10...")
    else:
        print("❌ API not ready after 20 seconds")
        return
    
    # Test different leagues
    leagues_to_test = [
        (3, "Premier League"),
        (4, "La Liga"),
        (5, "Bundesliga"),
        (6, "Serie A"),
        (7, "Ligue 1")
    ]
    
    for league_id, league_name in leagues_to_test:
        print(f"\n🔍 Testing {league_name} (ID: {league_id})")
        print("-" * 40)
        
        try:
            # Test API call
            response = requests.get(f"http://localhost:8000/stats/players?league_id={league_id}&limit=5", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print(f"✅ API returned {len(data)} players")
                
                if data:
                    # Show sample players
                    teams = set()
                    for player in data[:3]:
                        name = player.get('player_name', 'Unknown')
                        team = player.get('team_name', 'Unknown')
                        league = player.get('league_name', 'Unknown')
                        teams.add(team)
                        print(f"  • {name} ({team}) - {league}")
                    
                    print(f"📊 Teams represented: {len(teams)} teams")
                    print(f"🏟️ Teams: {', '.join(list(teams))}")
                else:
                    print("❌ No players returned")
            else:
                print(f"❌ API error: {response.status_code}")
                
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print(f"\n🎉 Fresh Data Test Complete!")
    print("=" * 50)

if __name__ == "__main__":
    test_fresh_data()
