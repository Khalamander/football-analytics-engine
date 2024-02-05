#!/usr/bin/env python3
"""
Load sample data into the database for testing.
This provides a quick way to test the full system without waiting for FBref scraping.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

from database import create_tables, DatabaseManager, League, Team, Player, PlayerStats
from data_processor import DataProcessor
import pandas as pd
from datetime import datetime

def load_sample_data_to_database():
    """Load sample data into the database."""
    print("🔄 Loading sample data into database...")
    
    # Initialize database
    db_manager = DatabaseManager()
    create_tables()
    
    # Create sample data
    data_processor = DataProcessor()
    sample_data = data_processor.create_sample_data()
    
    print(f"📊 Created sample data with {len(sample_data)} players")
    
    # Create a sample league
    with db_manager.get_session() as session:
        # Create league
        league = League(
            name="Sample League",
            country="Sample Country",
            level="1st Tier",
            season="2023-2024"
        )
        session.add(league)
        session.flush()
        
        # Create teams
        teams = {}
        for team_name in sample_data['league'].unique():
            team = Team(
                name=team_name,
                league_id=league.id,
                season="2023-2024"
            )
            session.add(team)
            session.flush()
            teams[team_name] = team
        
        # Create players and stats
        for _, row in sample_data.iterrows():
            # Get team
            team = teams.get(row['league'])
            if not team:
                continue
            
            # Create player
            player = Player(
                name=row['player_name'],
                team_id=team.id,
                league_id=league.id,
                position=row['position'],
                age=row['age'],
                season="2023-2024"
            )
            session.add(player)
            session.flush()
            
            # Create player stats
            player_stats = PlayerStats(
                player_id=player.id,
                season="2023-2024",
                matches_played=row.get('matches_played', 20),
                minutes_played=row.get('minutes_played', 1500),
                goals=row.get('goals', 0),
                assists=row.get('assists', 0),
                shots=row.get('shots', 0),
                shots_on_target=row.get('shots_on_target', 0),
                shots_on_target_pct=row.get('shots_on_target_rate', 0.0),
                goals_per_shot=row.get('goals_per_shot', 0.0),
                xG=row.get('xG', 0.0),
                xA=row.get('xA', 0.0),
                passes_completed=row.get('passes_completed', 0),
                passes_attempted=row.get('passes_attempted', 0),
                pass_accuracy=row.get('pass_accuracy', 0.0),
                progressive_passes=row.get('progressive_passes', 0),
                key_passes=row.get('key_passes', 0),
                tackles=row.get('tackles', 0),
                tackles_won=row.get('tackles_won', 0),
                interceptions=row.get('interceptions', 0),
                blocks=row.get('blocks', 0),
                clearances=row.get('clearances', 0),
                dribbles_attempted=row.get('dribbles_attempted', 0),
                dribbles_completed=row.get('dribbles_completed', 0),
                dribble_success_rate=row.get('dribble_success_rate', 0.0),
                duels_won=row.get('duels_won', 0),
                duels_attempted=row.get('duels_attempted', 0),
                aerial_duels_won=row.get('aerial_duels_won', 0),
                aerial_duels_attempted=row.get('aerial_duels_attempted', 0),
                fouls_committed=row.get('fouls_committed', 0),
                fouls_drawn=row.get('fouls_drawn', 0)
            )
            session.add(player_stats)
        
        session.commit()
        print("✅ Sample data loaded successfully into database!")
        
        # Verify data
        player_count = session.query(Player).count()
        stats_count = session.query(PlayerStats).count()
        print(f"📈 Database now contains:")
        print(f"   - {player_count} players")
        print(f"   - {stats_count} player stats records")
        print(f"   - 1 league (Sample League)")
        print(f"   - {len(teams)} teams")

if __name__ == "__main__":
    load_sample_data_to_database()
