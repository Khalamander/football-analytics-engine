"""
API client for the Football Analytics Engine.
Handles all API calls to the FastAPI backend.
"""
import requests
import pandas as pd
from typing import List, Dict, Any, Optional
import streamlit as st
try:
    from config import API_BASE_URL
except ImportError:
    API_BASE_URL = "http://localhost:8000"

class FootballAPIClient:
    """Client for interacting with the Football Analytics Engine API."""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def _make_request(self, endpoint: str, params: Dict = None) -> Dict[str, Any]:
        """Make a request to the API."""
        try:
            url = f"{self.base_url}{endpoint}"
            response = self.session.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            st.error("❌ Cannot connect to API server. Please start the API server with: `python run_api.py`")
            return {}
        except requests.exceptions.HTTPError as e:
            st.error(f"❌ API Error: {e}")
            return {}
        except Exception as e:
            st.error(f"❌ Unexpected error: {e}")
            return {}
    
    def health_check(self) -> bool:
        """Check if the API is healthy."""
        try:
            response = self._make_request("/health")
            return response.get("status") == "healthy"
        except:
            return False
    
    def get_leagues(self, season: str = None) -> List[Dict[str, Any]]:
        """Get all leagues."""
        params = {"season": season} if season else None
        return self._make_request("/leagues", params) or []
    
    def get_teams(self, league_id: int = None, season: str = None) -> List[Dict[str, Any]]:
        """Get all teams."""
        params = {}
        if league_id:
            params["league_id"] = league_id
        if season:
            params["season"] = season
        return self._make_request("/teams", params) or []
    
    def get_players(self, league_id: int = None, team_id: int = None, 
                   position: str = None, season: str = None, 
                   limit: int = 100, offset: int = 0) -> List[Dict[str, Any]]:
        """Get all players with optional filters."""
        params = {
            "limit": limit,
            "offset": offset
        }
        if league_id:
            params["league_id"] = league_id
        if team_id:
            params["team_id"] = team_id
        if position:
            params["position"] = position
        if season:
            params["season"] = season
        
        return self._make_request("/players", params) or []
    
    def get_player_stats(self, league_id: int = None, team_id: int = None,
                        position: str = None, season: str = None,
                        min_goals: int = None, min_assists: int = None,
                        min_minutes: int = None, min_age: int = None,
                        max_age: int = None, age: int = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get player statistics with filters."""
        params = {"limit": limit}
        if league_id:
            params["league_id"] = league_id
        if team_id:
            params["team_id"] = team_id
        if position:
            params["position"] = position
        if season:
            params["season"] = season
        if min_goals is not None:
            params["min_goals"] = min_goals
        if min_assists is not None:
            params["min_assists"] = min_assists
        if min_minutes is not None:
            params["min_minutes"] = min_minutes
        if min_age is not None:
            params["min_age"] = min_age
        if max_age is not None:
            params["max_age"] = max_age
        if age is not None:
            params["age"] = age
        
        return self._make_request("/stats/players", params) or []
    
    def get_top_goalscorers(self, season: str = None, league_id: int = None, 
                           limit: int = 10) -> List[Dict[str, Any]]:
        """Get top goalscorers."""
        params = {"limit": limit}
        if season:
            params["season"] = season
        if league_id:
            params["league_id"] = league_id
        
        return self._make_request("/stats/players/top-goalscorers", params) or []
    
    def get_top_assists(self, season: str = None, league_id: int = None, 
                       limit: int = 10) -> List[Dict[str, Any]]:
        """Get top assist makers."""
        params = {"limit": limit}
        if season:
            params["season"] = season
        if league_id:
            params["league_id"] = league_id
        
        return self._make_request("/stats/players/top-assists", params) or []
    
    def search_players(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search for players by name."""
        params = {"q": query, "limit": limit}
        return self._make_request("/search/players", params) or []
    
    def search_teams(self, query: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search for teams by name."""
        params = {"q": query, "limit": limit}
        return self._make_request("/search/teams", params) or []
    
    def get_custom_metrics(self) -> List[Dict[str, Any]]:
        """Get all available custom metrics."""
        return self._make_request("/metrics") or []
    
    def get_battle_royale_themes(self) -> List[Dict[str, Any]]:
        """Get all available Battle Royale themes."""
        return self._make_request("/battle-royale/themes") or []
    
    def create_battle_royale(self, theme: str, season: str = None, 
                           league_id: int = None, num_players: int = 8) -> Dict[str, Any]:
        """Create a Battle Royale competition."""
        params = {"num_players": num_players}
        if season:
            params["season"] = season
        if league_id:
            params["league_id"] = league_id
        
        return self._make_request(f"/battle-royale/{theme}", params) or {}
    
    def get_data_as_dataframe(self, data_type: str = "players", **kwargs) -> pd.DataFrame:
        """Get data as a pandas DataFrame."""
        if data_type == "players":
            data = self.get_players(**kwargs)
        elif data_type == "player_stats":
            data = self.get_player_stats(**kwargs)
        elif data_type == "teams":
            data = self.get_teams(**kwargs)
        elif data_type == "leagues":
            data = self.get_leagues(**kwargs)
        else:
            return pd.DataFrame()
        
        if not data:
            return pd.DataFrame()
        
        return pd.DataFrame(data)
    
    def get_available_seasons(self) -> List[str]:
        """Get all available seasons from the database."""
        leagues = self.get_leagues()
        seasons = list(set(league.get("season", "") for league in leagues if league.get("season")))
        return sorted(seasons, reverse=True)
    
    def get_available_positions(self) -> List[str]:
        """Get all available positions from the database."""
        players = self.get_players(limit=1000)  # Get more players to find all positions
        positions = list(set(player.get("position", "") for player in players if player.get("position")))
        return sorted(positions)
    
    def get_available_leagues(self) -> List[Dict[str, Any]]:
        """Get all available leagues with their IDs."""
        return self.get_leagues()
    
    def get_available_teams(self, league_id: int = None) -> List[Dict[str, Any]]:
        """Get all available teams with their IDs."""
        return self.get_teams(league_id=league_id)

# Global API client instance
api_client = FootballAPIClient()
