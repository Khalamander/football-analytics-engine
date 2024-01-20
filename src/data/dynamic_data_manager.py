"""
Dynamic Data Manager for Football Analytics Engine
Handles real-time data fetching, validation, and caching.
"""
import os
import sqlite3
import pandas as pd
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import requests
import json
from pathlib import Path

logger = logging.getLogger(__name__)

class DynamicDataManager:
    """Manages dynamic data fetching and validation."""
    
    def __init__(self, db_path: str = "data/football_analytics.db"):
        """Initialize the dynamic data manager."""
        self.db_path = db_path
        self.api_base_url = "http://localhost:8000"
        self.cache_duration = timedelta(hours=1)  # Cache data for 1 hour
        self._ensure_database_exists()
    
    def _ensure_database_exists(self):
        """Ensure the database exists and has proper schema."""
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        with sqlite3.connect(self.db_path) as conn:
            # Create tables if they don't exist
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
            
            conn.commit()
    
    def get_players_with_filters(self, 
                                league_id: Optional[int] = None,
                                team_id: Optional[int] = None,
                                position: Optional[str] = None,
                                min_age: Optional[int] = None,
                                max_age: Optional[int] = None,
                                min_goals: Optional[int] = None,
                                min_assists: Optional[int] = None,
                                min_minutes: Optional[int] = None,
                                limit: int = 100) -> List[Dict[str, Any]]:
        """Get players with dynamic filtering and real-time data fetching."""
        
        # Check cache first
        cache_key = self._generate_cache_key(locals())
        cached_data = self._get_from_cache(cache_key)
        if cached_data:
            logger.info(f"Returning cached data for query: {cache_key}")
            return cached_data
        
        # Fetch fresh data from API
        try:
            fresh_data = self._fetch_from_api(locals())
            if fresh_data:
                # Cache the results
                self._cache_data(cache_key, fresh_data)
                return fresh_data
        except Exception as e:
            logger.error(f"API fetch failed: {e}")
        
        # Fallback to database
        logger.info("Falling back to database query")
        return self._query_database(locals())
    
    def _fetch_from_api(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Fetch data from the API with proper error handling."""
        try:
            # Remove limit from params for API call
            api_params = {k: v for k, v in params.items() if k != 'limit' and v is not None}
            api_params['limit'] = params.get('limit', 100)
            
            response = requests.get(f"{self.api_base_url}/stats/players", params=api_params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            logger.info(f"Fetched {len(data)} players from API")
            return data
            
        except requests.exceptions.ConnectionError:
            logger.warning("API server not available, using database fallback")
            return []
        except requests.exceptions.Timeout:
            logger.warning("API request timed out, using database fallback")
            return []
        except Exception as e:
            logger.error(f"API fetch error: {e}")
            return []
    
    def _query_database(self, params: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Query the database with the given parameters."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            
            # Build the query
            query = """
                SELECT 
                    p.id as player_id,
                    p.name as player_name,
                    p.age,
                    p.position,
                    t.name as team_name,
                    l.name as league_name,
                    ps.season,
                    ps.matches_played,
                    ps.minutes_played,
                    ps.goals,
                    ps.assists,
                    ps.shots,
                    ps.shots_on_target,
                    ps.xG,
                    ps.xA,
                    ps.passes_completed,
                    ps.pass_accuracy,
                    ps.progressive_passes,
                    ps.key_passes,
                    ps.tackles,
                    ps.interceptions,
                    ps.dribbles_attempted,
                    ps.dribbles_completed,
                    ps.dribble_success_rate,
                    ps.duels_won,
                    ps.aerial_duels_won
                FROM players p
                LEFT JOIN player_stats ps ON p.id = ps.player_id
                LEFT JOIN teams t ON p.team_id = t.id
                LEFT JOIN leagues l ON p.league_id = l.id
                WHERE 1=1
            """
            
            query_params = []
            
            # Add filters
            if params.get('league_id'):
                query += " AND p.league_id = ?"
                query_params.append(params['league_id'])
            
            if params.get('team_id'):
                query += " AND p.team_id = ?"
                query_params.append(params['team_id'])
            
            if params.get('position'):
                query += " AND p.position LIKE ?"
                query_params.append(f"%{params['position']}%")
            
            if params.get('min_age'):
                query += " AND p.age >= ?"
                query_params.append(params['min_age'])
            
            if params.get('max_age'):
                query += " AND p.age <= ?"
                query_params.append(params['max_age'])
            
            if params.get('min_goals'):
                query += " AND ps.goals >= ?"
                query_params.append(params['min_goals'])
            
            if params.get('min_assists'):
                query += " AND ps.assists >= ?"
                query_params.append(params['min_assists'])
            
            if params.get('min_minutes'):
                query += " AND ps.minutes_played >= ?"
                query_params.append(params['min_minutes'])
            
            # Add limit
            query += f" LIMIT {params.get('limit', 100)}"
            
            cursor = conn.execute(query, query_params)
            rows = cursor.fetchall()
            
            # Convert to list of dictionaries
            result = []
            for row in rows:
                result.append(dict(row))
            
            logger.info(f"Database query returned {len(result)} players")
            return result
    
    def _generate_cache_key(self, params: Dict[str, Any]) -> str:
        """Generate a cache key from the parameters."""
        # Remove None values and sort for consistent keys
        clean_params = {k: v for k, v in params.items() if v is not None}
        return str(sorted(clean_params.items()))
    
    def _get_from_cache(self, cache_key: str) -> Optional[List[Dict[str, Any]]]:
        """Get data from cache if it's still valid."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                "SELECT data_json FROM data_cache WHERE query_hash = ? AND expires_at > ?",
                (cache_key, datetime.now())
            )
            row = cursor.fetchone()
            
            if row:
                return json.loads(row[0])
            return None
    
    def _cache_data(self, cache_key: str, data: List[Dict[str, Any]]):
        """Cache the data with expiration time."""
        expires_at = datetime.now() + self.cache_duration
        
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO data_cache (query_hash, data_json, expires_at) VALUES (?, ?, ?)",
                (cache_key, json.dumps(data), expires_at)
            )
            conn.commit()
    
    def validate_data_quality(self) -> Dict[str, Any]:
        """Validate the quality of the data in the database."""
        with sqlite3.connect(self.db_path) as conn:
            # Check total players
            total_players = conn.execute("SELECT COUNT(*) FROM players").fetchone()[0]
            
            # Check players with stats
            players_with_stats = conn.execute(
                "SELECT COUNT(DISTINCT p.id) FROM players p JOIN player_stats ps ON p.id = ps.player_id"
            ).fetchone()[0]
            
            # Check data completeness
            stats_completeness = {}
            for column in ['goals', 'assists', 'shots', 'xG', 'xA']:
                non_zero_count = conn.execute(
                    f"SELECT COUNT(*) FROM player_stats WHERE {column} > 0"
                ).fetchone()[0]
                stats_completeness[column] = {
                    'non_zero_count': non_zero_count,
                    'percentage': (non_zero_count / max(players_with_stats, 1)) * 100
                }
            
            return {
                'total_players': total_players,
                'players_with_stats': players_with_stats,
                'stats_completeness': stats_completeness,
                'data_quality_score': self._calculate_quality_score(stats_completeness)
            }
    
    def _calculate_quality_score(self, stats_completeness: Dict[str, Any]) -> float:
        """Calculate an overall data quality score."""
        scores = [stats['percentage'] for stats in stats_completeness.values()]
        return sum(scores) / len(scores) if scores else 0.0
    
    def auto_reload_data_if_needed(self) -> bool:
        """Automatically reload data if quality is below threshold."""
        quality_report = self.validate_data_quality()
        
        if quality_report['data_quality_score'] < 50.0:  # Threshold for auto-reload
            logger.warning("Data quality below threshold, triggering auto-reload")
            # Here you would trigger data reloading
            # For now, we'll just log it
            return True
        return False

# Global instance
data_manager = DynamicDataManager()
