"""
Data processing module for the Football Analytics Engine.
Handles data loading, cleaning, and preprocessing.
"""
import pandas as pd
import numpy as np
from typing import Optional, Dict, Any
from pathlib import Path
import io

class DataProcessor:
    """Handles all data processing operations."""
    
    def __init__(self):
        self.data = None
    
    def create_sample_data(self) -> pd.DataFrame:
        """Create sample football player data for testing purposes."""
        np.random.seed(42)  # For reproducible results
        
        players = [
            "Erling Haaland", "Kylian Mbappé", "Harry Kane", "Robert Lewandowski",
            "Kevin De Bruyne", "Luka Modrić", "Bruno Fernandes", "Jude Bellingham",
            "Virgil van Dijk", "Rúben Dias", "Achraf Hakimi", "Trent Alexander-Arnold",
            "Mohamed Salah", "Sadio Mané", "Neymar Jr", "Lionel Messi",
            "Cristiano Ronaldo", "Karim Benzema", "Luka Modrić", "Toni Kroos"
        ]
        
        positions = ["ST", "ST", "ST", "ST", "CM", "CM", "CAM", "CM", "CB", "CB", 
                    "RB", "RB", "RW", "LW", "LW", "RW", "ST", "ST", "CM", "CM"]
        leagues = ["Premier League", "Ligue 1", "Bundesliga", "La Liga"] * 5
        
        data = []
        for i, player in enumerate(players):
            # Generate realistic stats based on position
            if positions[i] == "ST":
                goals = np.random.poisson(20)
                shots = np.random.poisson(80)
                xG = goals * np.random.uniform(0.8, 1.2)
            elif positions[i] in ["CM", "CAM"]:
                goals = np.random.poisson(8)
                shots = np.random.poisson(40)
                xG = goals * np.random.uniform(0.6, 1.0)
            else:  # Defenders
                goals = np.random.poisson(3)
                shots = np.random.poisson(15)
                xG = goals * np.random.uniform(0.3, 0.8)
            
            player_data = {
                "player_name": player,
                "position": positions[i],
                "league": leagues[i],
                "age": np.random.randint(22, 32),
                "goals": goals,
                "assists": np.random.poisson(8),
                "shots": shots,
                "shots_on_target": int(shots * np.random.uniform(0.3, 0.5)),
                "xG": round(xG, 2),
                "passes_completed": np.random.randint(800, 2000),
                "pass_accuracy": np.random.uniform(0.75, 0.95),
                "progressive_passes": np.random.randint(50, 200),
                "key_passes": np.random.randint(20, 80),
                "tackles": np.random.randint(20, 100),
                "interceptions": np.random.randint(15, 80),
                "dribbles_attempted": np.random.randint(30, 150),
                "dribbles_completed": np.random.randint(15, 100),
                "duels_won": np.random.randint(100, 300),
                "aerial_duels_won": np.random.randint(20, 150),
                "minutes_played": np.random.randint(1500, 3000)
            }
            
            # Calculate derived metrics
            player_data["goals_per_shot"] = round(player_data["goals"] / player_data["shots"], 3)
            player_data["dribble_success_rate"] = round(
                player_data["dribbles_completed"] / player_data["dribbles_attempted"], 3
            )
            player_data["shots_on_target_rate"] = round(
                player_data["shots_on_target"] / player_data["shots"], 3
            )
            
            data.append(player_data)
        
        return pd.DataFrame(data)
    
    def load_csv(self, file) -> pd.DataFrame:
        """Load data from uploaded CSV file."""
        try:
            # Read CSV from uploaded file
            if hasattr(file, 'read'):
                content = file.read()
                if isinstance(content, bytes):
                    content = content.decode('utf-8')
                df = pd.read_csv(io.StringIO(content))
            else:
                df = pd.read_csv(file)
            
            # Basic data cleaning
            df = self._clean_data(df)
            
            return df
            
        except Exception as e:
            raise Exception(f"Error loading CSV file: {str(e)}")
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and standardize the data."""
        # Remove duplicates
        df = df.drop_duplicates()
        
        # Standardize column names
        df.columns = df.columns.str.lower().str.replace(' ', '_')
        
        # Handle missing values
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        df[numeric_columns] = df[numeric_columns].fillna(0)
        
        # Ensure required columns exist
        required_columns = ['player_name', 'position', 'league']
        for col in required_columns:
            if col not in df.columns:
                if col == 'player_name':
                    # Try alternative column names
                    alt_names = ['name', 'player', 'player_name']
                    for alt_name in alt_names:
                        if alt_name in df.columns:
                            df[col] = df[alt_name]
                            break
                    else:
                        raise ValueError(f"Required column '{col}' not found")
                else:
                    # Create default values for missing required columns
                    if col == 'position':
                        df[col] = 'Unknown'
                    elif col == 'league':
                        df[col] = 'Unknown'
        
        return df
    
    def validate_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Validate data quality and return validation report."""
        report = {
            "total_players": len(df),
            "missing_values": df.isnull().sum().to_dict(),
            "data_types": df.dtypes.to_dict(),
            "unique_values": {},
            "warnings": []
        }
        
        # Check for required columns
        required_columns = ['player_name', 'position', 'league']
        missing_required = [col for col in required_columns if col not in df.columns]
        if missing_required:
            report["warnings"].append(f"Missing required columns: {missing_required}")
        
        # Check for duplicate players
        if 'player_name' in df.columns:
            duplicates = df['player_name'].duplicated().sum()
            if duplicates > 0:
                report["warnings"].append(f"Found {duplicates} duplicate player names")
        
        # Check data ranges
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            if col in ['goals', 'assists', 'shots']:
                negative_values = (df[col] < 0).sum()
                if negative_values > 0:
                    report["warnings"].append(f"Found {negative_values} negative values in {col}")
        
        # Count unique values for categorical columns
        categorical_columns = df.select_dtypes(include=['object']).columns
        for col in categorical_columns:
            report["unique_values"][col] = df[col].nunique()
        
        return report
