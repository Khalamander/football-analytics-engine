#!/usr/bin/env python3
"""
Fresh Data Loading Script
Loads comprehensive football data into the database for the overhauled system.
"""
import os
import sys
import sqlite3
import pandas as pd
from pathlib import Path
import logging

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from data.data_scraper import FootballDataScraper
from data.dynamic_data_manager import DynamicDataManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_fresh_data():
    """Load fresh football data into the database."""
    print("🚀 Starting Fresh Data Loading Process")
    print("=" * 50)
    
    try:
        # Initialize data manager
        data_manager = DynamicDataManager()
        
        # Initialize data scraper
        scraper = FootballDataScraper()
        
        # Load data for multiple leagues
        leagues_to_load = [
            ("Premier League", "2023-2024"),
            ("La Liga", "2023-2024"),
            ("Bundesliga", "2023-2024"),
            ("Serie A", "2023-2024"),
            ("Ligue 1", "2023-2024")
        ]
        
        total_players_loaded = 0
        
        for league_name, season in leagues_to_load:
            print(f"\n📊 Loading {league_name} ({season})...")
            
            try:
                # Scrape data for the league
                league_data = scraper.scrape_league_data(league_name, season)
                
                if league_data:
                    # Save to database
                    players_saved = save_league_data(data_manager, league_data, league_name, season)
                    total_players_loaded += players_saved
                    print(f"✅ Loaded {players_saved} players from {league_name}")
                else:
                    print(f"⚠️ No data found for {league_name}")
                    
            except Exception as e:
                print(f"❌ Error loading {league_name}: {e}")
                continue
        
        print(f"\n🎉 Data Loading Complete!")
        print(f"📊 Total players loaded: {total_players_loaded}")
        
        # Validate data quality
        print("\n🔍 Validating data quality...")
        quality_report = data_manager.validate_data_quality()
        
        print(f"📈 Data Quality Score: {quality_report['data_quality_score']:.1f}%")
        print(f"👥 Total Players: {quality_report['total_players']}")
        print(f"📊 Players with Stats: {quality_report['players_with_stats']}")
        
        # Show statistics completeness
        print("\n📋 Statistics Completeness:")
        for stat, info in quality_report['stats_completeness'].items():
            print(f"  {stat.upper()}: {info['percentage']:.1f}% ({info['non_zero_count']} players)")
        
        return True
        
    except Exception as e:
        print(f"❌ Fatal error during data loading: {e}")
        return False

def save_league_data(data_manager: DynamicDataManager, league_data: pd.DataFrame, 
                    league_name: str, season: str) -> int:
    """Save league data to the database."""
    try:
        with sqlite3.connect(data_manager.db_path) as conn:
            # Get or create league
            league_id = get_or_create_league(conn, league_name, season)
            
            players_saved = 0
            
            for _, row in league_data.iterrows():
                try:
                    # Get or create team
                    team_id = get_or_create_team(conn, row.get('team_name', 'Unknown'), league_id, season)
                    
                    # Create player
                    player_id = create_player(conn, row, team_id, league_id, season)
                    
                    # Create player stats
                    create_player_stats(conn, row, player_id, season)
                    
                    players_saved += 1
                    
                except Exception as e:
                    logger.error(f"Error saving player {row.get('player_name', 'Unknown')}: {e}")
                    continue
            
            conn.commit()
            return players_saved
            
    except Exception as e:
        logger.error(f"Error saving league data: {e}")
        return 0

def get_or_create_league(conn: sqlite3.Connection, league_name: str, season: str) -> int:
    """Get or create a league and return its ID."""
    cursor = conn.execute(
        "SELECT id FROM leagues WHERE name = ? AND season = ?",
        (league_name, season)
    )
    row = cursor.fetchone()
    
    if row:
        return row[0]
    else:
        cursor = conn.execute(
            "INSERT INTO leagues (name, season) VALUES (?, ?)",
            (league_name, season)
        )
        return cursor.lastrowid

def get_or_create_team(conn: sqlite3.Connection, team_name: str, league_id: int, season: str) -> int:
    """Get or create a team and return its ID."""
    cursor = conn.execute(
        "SELECT id FROM teams WHERE name = ? AND league_id = ? AND season = ?",
        (team_name, league_id, season)
    )
    row = cursor.fetchone()
    
    if row:
        return row[0]
    else:
        cursor = conn.execute(
            "INSERT INTO teams (name, league_id, season) VALUES (?, ?, ?)",
            (team_name, league_id, season)
        )
        return cursor.lastrowid

def create_player(conn: sqlite3.Connection, row: pd.Series, team_id: int, league_id: int, season: str) -> int:
    """Create a player and return its ID."""
    cursor = conn.execute(
        "INSERT INTO players (name, age, position, team_id, league_id, season) VALUES (?, ?, ?, ?, ?, ?)",
        (
            row.get('player_name', 'Unknown'),
            row.get('age', 0),
            row.get('position', 'Unknown'),
            team_id,
            league_id,
            season
        )
    )
    return cursor.lastrowid

def create_player_stats(conn: sqlite3.Connection, row: pd.Series, player_id: int, season: str):
    """Create player statistics record."""
    conn.execute(
        """INSERT INTO player_stats (
            player_id, season, matches_played, minutes_played, goals, assists,
            shots, shots_on_target, xG, xA, passes_completed, pass_accuracy,
            progressive_passes, key_passes, tackles, interceptions,
            dribbles_attempted, dribbles_completed, dribble_success_rate,
            duels_won, aerial_duels_won
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            player_id, season,
            row.get('matches_played', 0),
            row.get('minutes_played', 0),
            row.get('goals', 0),
            row.get('assists', 0),
            row.get('shots', 0),
            row.get('shots_on_target', 0),
            row.get('xG', 0.0),
            row.get('xA', 0.0),
            row.get('passes_completed', 0),
            row.get('pass_accuracy', 0.0),
            row.get('progressive_passes', 0),
            row.get('key_passes', 0),
            row.get('tackles', 0),
            row.get('interceptions', 0),
            row.get('dribbles_attempted', 0),
            row.get('dribbles_completed', 0),
            row.get('dribble_success_rate', 0.0),
            row.get('duels_won', 0),
            row.get('aerial_duels_won', 0)
        )
    )

if __name__ == "__main__":
    success = load_fresh_data()
    if success:
        print("\n✅ Data loading completed successfully!")
        print("🚀 You can now use the overhauled Football Analytics Engine!")
    else:
        print("\n❌ Data loading failed!")
        sys.exit(1)
