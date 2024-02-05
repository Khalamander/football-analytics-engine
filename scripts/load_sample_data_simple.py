#!/usr/bin/env python3
"""
Simple data loading script for testing the overhauled system
Creates sample data to test the new components.
"""
import os
import sys
import sqlite3
import pandas as pd
from pathlib import Path
import random

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

def create_sample_data():
    """Create sample football data for testing."""
    print("🚀 Creating Sample Data for Overhauled System")
    print("=" * 50)
    
    # Ensure data directory exists
    os.makedirs("data", exist_ok=True)
    
    # Create database
    db_path = "data/football_analytics.db"
    
    with sqlite3.connect(db_path) as conn:
        # Create tables
        conn.execute("""
            CREATE TABLE IF NOT EXISTS players (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                age INTEGER,
                position TEXT,
                team_id INTEGER,
                league_id INTEGER,
                season TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.execute("""
            CREATE TABLE IF NOT EXISTS player_stats (
                id INTEGER PRIMARY KEY,
                player_id INTEGER,
                season TEXT,
                matches_played INTEGER DEFAULT 0,
                minutes_played INTEGER DEFAULT 0,
                goals INTEGER DEFAULT 0,
                assists INTEGER DEFAULT 0,
                shots INTEGER DEFAULT 0,
                shots_on_target INTEGER DEFAULT 0,
                xG REAL DEFAULT 0.0,
                xA REAL DEFAULT 0.0,
                passes_completed INTEGER DEFAULT 0,
                pass_accuracy REAL DEFAULT 0.0,
                progressive_passes INTEGER DEFAULT 0,
                key_passes INTEGER DEFAULT 0,
                tackles INTEGER DEFAULT 0,
                interceptions INTEGER DEFAULT 0,
                dribbles_attempted INTEGER DEFAULT 0,
                dribbles_completed INTEGER DEFAULT 0,
                dribble_success_rate REAL DEFAULT 0.0,
                duels_won INTEGER DEFAULT 0,
                aerial_duels_won INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (player_id) REFERENCES players (id)
            )
        """)
        
        conn.execute("""
            CREATE TABLE IF NOT EXISTS teams (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                league_id INTEGER,
                season TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.execute("""
            CREATE TABLE IF NOT EXISTS leagues (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                country TEXT,
                season TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        conn.execute("""
            CREATE TABLE IF NOT EXISTS data_cache (
                id INTEGER PRIMARY KEY,
                query_hash TEXT UNIQUE,
                data_json TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP
            )
        """)
        
        # Clear existing data
        conn.execute("DELETE FROM player_stats")
        conn.execute("DELETE FROM players")
        conn.execute("DELETE FROM teams")
        conn.execute("DELETE FROM leagues")
        
        # Create leagues
        leagues = [
            (1, "Premier League", "England", "2023-2024"),
            (2, "La Liga", "Spain", "2023-2024"),
            (3, "Bundesliga", "Germany", "2023-2024"),
            (4, "Serie A", "Italy", "2023-2024"),
            (5, "Ligue 1", "France", "2023-2024")
        ]
        
        for league_id, name, country, season in leagues:
            conn.execute(
                "INSERT INTO leagues (id, name, country, season) VALUES (?, ?, ?, ?)",
                (league_id, name, country, season)
            )
        
        # Create teams
        teams_data = [
            # Premier League teams
            (1, "Arsenal", 1, "2023-2024"),
            (2, "Manchester City", 1, "2023-2024"),
            (3, "Liverpool", 1, "2023-2024"),
            (4, "Chelsea", 1, "2023-2024"),
            (5, "Manchester United", 1, "2023-2024"),
            
            # La Liga teams
            (6, "Real Madrid", 2, "2023-2024"),
            (7, "Barcelona", 2, "2023-2024"),
            (8, "Atletico Madrid", 2, "2023-2024"),
            (9, "Real Sociedad", 2, "2023-2024"),
            (10, "Villarreal", 2, "2023-2024"),
            
            # Bundesliga teams
            (11, "Bayern Munich", 3, "2023-2024"),
            (12, "Borussia Dortmund", 3, "2023-2024"),
            (13, "RB Leipzig", 3, "2023-2024"),
            (14, "Bayer Leverkusen", 3, "2023-2024"),
            (15, "Eintracht Frankfurt", 3, "2023-2024"),
        ]
        
        for team_id, name, league_id, season in teams_data:
            conn.execute(
                "INSERT INTO teams (id, name, league_id, season) VALUES (?, ?, ?, ?)",
                (team_id, name, league_id, season)
            )
        
        # Create players with realistic data
        player_id = 1
        positions = ["FW", "MF", "DF", "GK"]
        
        for team_id, team_name, league_id, season in teams_data:
            # Create 5-8 players per team
            num_players = random.randint(5, 8)
            
            for i in range(num_players):
                position = random.choice(positions)
                age = random.randint(18, 35)
                
                # Create player name
                if team_name == "Arsenal":
                    player_name = f"Arsenal Player {i+1}"
                elif team_name == "Manchester City":
                    player_name = f"City Player {i+1}"
                elif team_name == "Real Madrid":
                    player_name = f"Madrid Player {i+1}"
                elif team_name == "Barcelona":
                    player_name = f"Barca Player {i+1}"
                elif team_name == "Bayern Munich":
                    player_name = f"Bayern Player {i+1}"
                else:
                    player_name = f"{team_name} Player {i+1}"
                
                # Insert player
                conn.execute(
                    "INSERT INTO players (id, name, age, position, team_id, league_id, season) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (player_id, player_name, age, position, team_id, league_id, "2023-2024")
                )
                
                # Create realistic stats based on position
                if position == "FW":
                    goals = random.randint(0, 25)
                    assists = random.randint(0, 10)
                    shots = random.randint(goals, goals * 3)
                    shots_on_target = random.randint(goals, shots)
                    xG = round(goals * random.uniform(0.8, 1.2), 1)
                    xA = round(assists * random.uniform(0.8, 1.2), 1)
                    passes_completed = random.randint(200, 800)
                    pass_accuracy = round(random.uniform(75, 95), 1)
                    key_passes = random.randint(10, 50)
                    tackles = random.randint(5, 30)
                    interceptions = random.randint(5, 25)
                    dribbles_attempted = random.randint(20, 80)
                    dribbles_completed = random.randint(10, dribbles_attempted)
                    dribble_success_rate = round((dribbles_completed / dribbles_attempted) * 100, 1) if dribbles_attempted > 0 else 0
                    duels_won = random.randint(20, 60)
                    aerial_duels_won = random.randint(5, 25)
                    
                elif position == "MF":
                    goals = random.randint(0, 15)
                    assists = random.randint(0, 15)
                    shots = random.randint(goals, goals * 4)
                    shots_on_target = random.randint(goals, shots)
                    xG = round(goals * random.uniform(0.8, 1.2), 1)
                    xA = round(assists * random.uniform(0.8, 1.2), 1)
                    passes_completed = random.randint(400, 1200)
                    pass_accuracy = round(random.uniform(80, 95), 1)
                    key_passes = random.randint(20, 80)
                    tackles = random.randint(15, 50)
                    interceptions = random.randint(10, 40)
                    dribbles_attempted = random.randint(15, 60)
                    dribbles_completed = random.randint(8, dribbles_attempted)
                    dribble_success_rate = round((dribbles_completed / dribbles_attempted) * 100, 1) if dribbles_attempted > 0 else 0
                    duels_won = random.randint(30, 80)
                    aerial_duels_won = random.randint(5, 20)
                    
                elif position == "DF":
                    goals = random.randint(0, 8)
                    assists = random.randint(0, 8)
                    shots = random.randint(goals, goals * 5)
                    shots_on_target = random.randint(goals, shots)
                    xG = round(goals * random.uniform(0.8, 1.2), 1)
                    xA = round(assists * random.uniform(0.8, 1.2), 1)
                    passes_completed = random.randint(300, 1000)
                    pass_accuracy = round(random.uniform(75, 90), 1)
                    key_passes = random.randint(5, 30)
                    tackles = random.randint(30, 80)
                    interceptions = random.randint(20, 60)
                    dribbles_attempted = random.randint(5, 30)
                    dribbles_completed = random.randint(3, dribbles_attempted)
                    dribble_success_rate = round((dribbles_completed / dribbles_attempted) * 100, 1) if dribbles_attempted > 0 else 0
                    duels_won = random.randint(40, 100)
                    aerial_duels_won = random.randint(15, 50)
                    
                else:  # GK
                    goals = 0
                    assists = random.randint(0, 3)
                    shots = 0
                    shots_on_target = 0
                    xG = 0.0
                    xA = round(assists * random.uniform(0.8, 1.2), 1)
                    passes_completed = random.randint(100, 400)
                    pass_accuracy = round(random.uniform(70, 85), 1)
                    key_passes = random.randint(0, 10)
                    tackles = random.randint(0, 5)
                    interceptions = random.randint(0, 5)
                    dribbles_attempted = random.randint(0, 5)
                    dribbles_completed = random.randint(0, dribbles_attempted)
                    dribble_success_rate = round((dribbles_completed / dribbles_attempted) * 100, 1) if dribbles_attempted > 0 else 0
                    duels_won = random.randint(0, 10)
                    aerial_duels_won = random.randint(0, 5)
                
                # Calculate derived metrics
                progressive_passes = random.randint(10, int(passes_completed * 0.3))
                matches_played = random.randint(15, 38)
                minutes_played = matches_played * random.randint(60, 90)
                
                # Insert player stats
                conn.execute(
                    """INSERT INTO player_stats (
                        player_id, season, matches_played, minutes_played, goals, assists,
                        shots, shots_on_target, xG, xA, passes_completed, pass_accuracy,
                        progressive_passes, key_passes, tackles, interceptions,
                        dribbles_attempted, dribbles_completed, dribble_success_rate,
                        duels_won, aerial_duels_won
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        player_id, "2023-2024", matches_played, minutes_played, goals, assists,
                        shots, shots_on_target, xG, xA, passes_completed, pass_accuracy,
                        progressive_passes, key_passes, tackles, interceptions,
                        dribbles_attempted, dribbles_completed, dribble_success_rate,
                        duels_won, aerial_duels_won
                    )
                )
                
                player_id += 1
        
        conn.commit()
        
        # Get final counts
        cursor = conn.execute("SELECT COUNT(*) FROM players")
        player_count = cursor.fetchone()[0]
        
        cursor = conn.execute("SELECT COUNT(*) FROM teams")
        team_count = cursor.fetchone()[0]
        
        cursor = conn.execute("SELECT COUNT(*) FROM leagues")
        league_count = cursor.fetchone()[0]
        
        print(f"✅ Created {league_count} leagues")
        print(f"✅ Created {team_count} teams")
        print(f"✅ Created {player_count} players with stats")
        print(f"✅ Database ready at: {db_path}")
        
        return True

if __name__ == "__main__":
    success = create_sample_data()
    if success:
        print("\n🎉 Sample data created successfully!")
        print("🚀 You can now test the overhauled Football Analytics Engine!")
    else:
        print("\n❌ Sample data creation failed!")
        sys.exit(1)
