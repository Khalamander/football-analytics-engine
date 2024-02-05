#!/usr/bin/env python3
"""
Test script to check available leagues in soccerdata.
"""
import soccerdata as sd
import sys

def test_available_leagues():
    """Test what leagues are available in soccerdata."""
    print("Testing available leagues in soccerdata...")
    
    try:
        # Initialize FBref
        fbref = sd.FBref()
        print("✅ FBref initialized successfully")
        
        # Try to get some basic data to see what's available
        print("\nTrying to get team season stats...")
        
        # Try different approaches to get available leagues
        try:
            # Method 1: Try to get team stats without specifying league
            team_stats = fbref.read_team_season_stats(stat_type='standard')
            print(f"✅ Got team stats: {len(team_stats)} records")
            if not team_stats.empty:
                print(f"   Columns: {list(team_stats.columns)}")
                if 'comp' in team_stats.columns:
                    leagues = team_stats['comp'].unique()
                    print(f"   Available leagues: {list(leagues)}")
        except Exception as e:
            print(f"❌ Method 1 failed: {e}")
        
        try:
            # Method 2: Try to get player stats
            player_stats = fbref.read_player_season_stats(stat_type='standard')
            print(f"✅ Got player stats: {len(player_stats)} records")
            if not player_stats.empty:
                print(f"   Columns: {list(player_stats.columns)}")
                if 'comp' in player_stats.columns:
                    leagues = player_stats['comp'].unique()
                    print(f"   Available leagues: {list(leagues)}")
        except Exception as e:
            print(f"❌ Method 2 failed: {e}")
        
        # Method 3: Try specific leagues
        test_leagues = [
            "ENG-Premier League",
            "Premier League", 
            "Big 5 European Leagues Combined",
            "ESP-La Liga",
            "La Liga",
            "GER-Bundesliga",
            "Bundesliga"
        ]
        
        print(f"\nTesting specific league identifiers...")
        for league in test_leagues:
            try:
                fbref_test = sd.FBref(leagues=[league], seasons=['2023-2024'])
                team_stats = fbref_test.read_team_season_stats(stat_type='standard')
                print(f"✅ {league}: {len(team_stats)} records")
            except Exception as e:
                print(f"❌ {league}: {str(e)[:100]}...")
        
    except Exception as e:
        print(f"❌ Error initializing FBref: {e}")

if __name__ == "__main__":
    test_available_leagues()
