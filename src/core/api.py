"""
FastAPI application for the Football Analytics Engine.
Provides REST API endpoints for data access and analysis.
"""
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi import Path as FastAPIPath
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, asc
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from datetime import datetime
import pandas as pd

try:
    from models.database import get_database, League, Team, Player, PlayerStats, TeamStats, DataUpdateLog
except ImportError:
    # Fallback for when running outside the src directory
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).parent.parent))
    from models.database import get_database, League, Team, Player, PlayerStats, TeamStats, DataUpdateLog
try:
    from metrics_engine import CustomMetricsEngine
    from visualization.visualizer import FootballVisualizer
    from battle_royale import BattleRoyaleSystem
except ImportError:
    # These are not used in the API, so we can skip them
    pass

# Initialize FastAPI app
app = FastAPI(
    title="Football Analytics Engine API",
    description="REST API for football data analysis and custom metrics",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for API responses
class PlayerResponse(BaseModel):
    id: int
    name: str
    team_name: str
    league_name: str
    position: Optional[str]
    age: Optional[int]
    season: str
    
    class Config:
        from_attributes = True

class PlayerStatsResponse(BaseModel):
    player_id: int
    player_name: str
    position: str
    age: int
    team_name: str
    league_name: str
    season: str
    matches_played: int
    minutes_played: int
    goals: int
    assists: int
    shots: int
    shots_on_target: int
    xG: float
    xA: float
    passes_completed: int
    pass_accuracy: float
    progressive_passes: int
    key_passes: int
    tackles: int
    interceptions: int
    dribbles_attempted: int
    dribbles_completed: int
    dribble_success_rate: float
    duels_won: int
    aerial_duels_won: int
    # Calculated fields
    goals_per_shot: float
    shots_on_target_rate: float
    dribble_success_rate_calc: float
    
    class Config:
        from_attributes = True

class TeamResponse(BaseModel):
    id: int
    name: str
    league_name: str
    season: str
    
    class Config:
        from_attributes = True

class TeamStatsResponse(BaseModel):
    team_id: int
    team_name: str
    league_name: str
    season: str
    matches_played: int
    wins: int
    draws: int
    losses: int
    goals_for: int
    goals_against: int
    goal_difference: int
    points: int
    possession: float
    shots: int
    shots_on_target: int
    xG: float
    xGA: float
    
    class Config:
        from_attributes = True

class LeagueResponse(BaseModel):
    id: int
    name: str
    country: Optional[str]
    level: Optional[str]
    season: str
    
    class Config:
        from_attributes = True

class CustomMetricResponse(BaseModel):
    name: str
    description: str
    formula: Dict[str, float]

class BattleRoyaleResponse(BaseModel):
    theme: str
    description: str
    players: List[str]
    scores: Dict[str, float]
    winner: Optional[str]

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.utcnow()}

# League endpoints
@app.get("/leagues", response_model=List[LeagueResponse])
async def get_leagues(
    season: Optional[str] = Query(None, description="Filter by season"),
    db: Session = Depends(get_database)
):
    """Get all leagues or filter by season."""
    query = db.query(League)
    if season:
        query = query.filter(League.season == season)
    
    leagues = query.all()
    return leagues

@app.get("/leagues/{league_id}", response_model=LeagueResponse)
async def get_league(
    league_id: int = FastAPIPath(..., description="League ID"),
    db: Session = Depends(get_database)
):
    """Get a specific league by ID."""
    league = db.query(League).filter(League.id == league_id).first()
    if not league:
        raise HTTPException(status_code=404, detail="League not found")
    return league

# Team endpoints
@app.get("/teams", response_model=List[TeamResponse])
async def get_teams(
    league_id: Optional[int] = Query(None, description="Filter by league ID"),
    season: Optional[str] = Query(None, description="Filter by season"),
    db: Session = Depends(get_database)
):
    """Get all teams or filter by league/season."""
    query = db.query(Team)
    if league_id:
        query = query.filter(Team.league_id == league_id)
    if season:
        query = query.filter(Team.season == season)
    
    teams = query.all()
    return teams

@app.get("/teams/{team_id}", response_model=TeamResponse)
async def get_team(
    team_id: int = FastAPIPath(..., description="Team ID"),
    db: Session = Depends(get_database)
):
    """Get a specific team by ID."""
    team = db.query(Team).filter(Team.id == team_id).first()
    if not team:
        raise HTTPException(status_code=404, detail="Team not found")
    return team

@app.get("/teams/{team_id}/stats", response_model=List[TeamStatsResponse])
async def get_team_stats(
    team_id: int = FastAPIPath(..., description="Team ID"),
    season: Optional[str] = Query(None, description="Filter by season"),
    db: Session = Depends(get_database)
):
    """Get team statistics."""
    query = db.query(TeamStats).filter(TeamStats.team_id == team_id)
    if season:
        query = query.filter(TeamStats.season == season)
    
    stats = query.all()
    return stats

# Player endpoints
@app.get("/players", response_model=List[PlayerResponse])
async def get_players(
    league_id: Optional[int] = Query(None, description="Filter by league ID"),
    team_id: Optional[int] = Query(None, description="Filter by league ID"),
    position: Optional[str] = Query(None, description="Filter by position"),
    season: Optional[str] = Query(None, description="Filter by season"),
    limit: int = Query(100, description="Maximum number of results"),
    offset: int = Query(0, description="Number of results to skip"),
    db: Session = Depends(get_database)
):
    """Get all players with optional filters."""
    # Build the query with proper joins
    query = db.query(
        Player.id,
        Player.name,
        Player.position,
        Player.age,
        Player.season,
        Team.name.label('team_name'),
        League.name.label('league_name')
    ).join(Team, Player.team_id == Team.id)\
     .join(League, Player.league_id == League.id)
    
    if league_id:
        query = query.filter(Player.league_id == league_id)
    if team_id:
        query = query.filter(Player.team_id == team_id)
    if position:
        query = query.filter(Player.position == position)
    if season:
        query = query.filter(Player.season == season)
    
    players = query.offset(offset).limit(limit).all()
    
    # Convert to response format
    result = []
    for player in players:
        result.append(PlayerResponse(
            id=player.id,
            name=player.name,
            position=player.position,
            age=player.age,
            season=player.season,
            team_name=player.team_name,
            league_name=player.league_name
        ))
    
    return result

@app.get("/players/{player_id}", response_model=PlayerResponse)
async def get_player(
    player_id: int = FastAPIPath(..., description="Player ID"),
    db: Session = Depends(get_database)
):
    """Get a specific player by ID."""
    player = db.query(Player).filter(Player.id == player_id).first()
    if not player:
        raise HTTPException(status_code=404, detail="Player not found")
    return player

@app.get("/players/{player_id}/stats", response_model=List[PlayerStatsResponse])
async def get_player_stats(
    player_id: int = FastAPIPath(..., description="Player ID"),
    season: Optional[str] = Query(None, description="Filter by season"),
    db: Session = Depends(get_database)
):
    """Get player statistics."""
    query = db.query(PlayerStats).filter(PlayerStats.player_id == player_id)
    if season:
        query = query.filter(PlayerStats.season == season)
    
    stats = query.all()
    return stats

# Player statistics endpoints
@app.get("/stats/players", response_model=List[PlayerStatsResponse])
async def get_all_player_stats(
    league_id: Optional[int] = Query(None, description="Filter by league ID"),
    team_id: Optional[int] = Query(None, description="Filter by team ID"),
    position: Optional[str] = Query(None, description="Filter by position"),
    season: Optional[str] = Query(None, description="Filter by season"),
    min_goals: Optional[int] = Query(None, description="Minimum goals"),
    min_assists: Optional[int] = Query(None, description="Minimum assists"),
    min_minutes: Optional[int] = Query(None, description="Minimum minutes played"),
    min_age: Optional[int] = Query(None, description="Minimum age"),
    max_age: Optional[int] = Query(None, description="Maximum age"),
    age: Optional[int] = Query(None, description="Exact age"),
    limit: int = Query(100, description="Maximum number of results"),
    offset: int = Query(0, description="Number of results to skip"),
    db: Session = Depends(get_database)
):
    """Get player statistics with filters."""
    # Build the query with proper joins
    query = db.query(
        PlayerStats.player_id,
        Player.name.label('player_name'),
        Player.position,
        Player.age,
        Team.name.label('team_name'),
        League.name.label('league_name'),
        PlayerStats.season,
        PlayerStats.matches_played,
        PlayerStats.minutes_played,
        PlayerStats.goals,
        PlayerStats.assists,
        PlayerStats.shots,
        PlayerStats.shots_on_target,
        PlayerStats.xG,
        PlayerStats.xA,
        PlayerStats.passes_completed,
        PlayerStats.pass_accuracy,
        PlayerStats.progressive_passes,
        PlayerStats.key_passes,
        PlayerStats.tackles,
        PlayerStats.interceptions,
        PlayerStats.dribbles_attempted,
        PlayerStats.dribbles_completed,
        PlayerStats.dribble_success_rate,
        PlayerStats.duels_won,
        PlayerStats.aerial_duels_won,
        # Add calculated fields
        (PlayerStats.goals / PlayerStats.shots).label('goals_per_shot'),
        (PlayerStats.shots_on_target / PlayerStats.shots).label('shots_on_target_rate'),
        (PlayerStats.dribbles_completed / PlayerStats.dribbles_attempted).label('dribble_success_rate_calc')
    ).join(Player, PlayerStats.player_id == Player.id)\
     .join(Team, Player.team_id == Team.id)\
     .join(League, Player.league_id == League.id)\
     .filter(~Player.name.like('% Player %'))  # Filter out synthetic players
    
    if league_id:
        query = query.filter(Player.league_id == league_id)
    if team_id:
        query = query.filter(Player.team_id == team_id)
    if position:
        query = query.filter(Player.position == position)
    if season:
        query = query.filter(PlayerStats.season == season)
    if min_goals is not None:
        query = query.filter(PlayerStats.goals >= min_goals)
    if min_assists is not None:
        query = query.filter(PlayerStats.assists >= min_assists)
    if min_minutes is not None:
        query = query.filter(PlayerStats.minutes_played >= min_minutes)
    if min_age is not None:
        query = query.filter(Player.age >= min_age)
    if max_age is not None:
        query = query.filter(Player.age <= max_age)
    if age is not None:
        query = query.filter(Player.age == age)
    
    # Add random ordering to get diverse results
    import random
    stats = query.order_by(func.random()).offset(offset).limit(limit).all()
    
    # Convert to response format
    result = []
    for stat in stats:
        result.append(PlayerStatsResponse(
            player_id=stat.player_id,
            player_name=stat.player_name,
            position=stat.position or "Unknown",
            age=stat.age or 0,
            team_name=stat.team_name,
            league_name=stat.league_name,
            season=stat.season,
            matches_played=stat.matches_played,
            minutes_played=stat.minutes_played,
            goals=stat.goals,
            assists=stat.assists,
            shots=stat.shots,
            shots_on_target=stat.shots_on_target,
            xG=stat.xG,
            xA=stat.xA,
            passes_completed=stat.passes_completed,
            pass_accuracy=stat.pass_accuracy,
            progressive_passes=stat.progressive_passes,
            key_passes=stat.key_passes,
            tackles=stat.tackles,
            interceptions=stat.interceptions,
            dribbles_attempted=stat.dribbles_attempted,
            dribbles_completed=stat.dribbles_completed,
            dribble_success_rate=stat.dribble_success_rate,
            duels_won=stat.duels_won,
            aerial_duels_won=stat.aerial_duels_won,
            # Calculated fields
            goals_per_shot=stat.goals_per_shot if stat.goals_per_shot is not None else 0.0,
            shots_on_target_rate=stat.shots_on_target_rate if stat.shots_on_target_rate is not None else 0.0,
            dribble_success_rate_calc=stat.dribble_success_rate_calc if stat.dribble_success_rate_calc is not None else 0.0
        ))
    
    return result

@app.get("/stats/players/top-goalscorers")
async def get_top_goalscorers(
    season: Optional[str] = Query(None, description="Filter by season"),
    league_id: Optional[int] = Query(None, description="Filter by league ID"),
    limit: int = Query(10, description="Number of top scorers"),
    db: Session = Depends(get_database)
):
    """Get top goalscorers."""
    query = db.query(PlayerStats).join(Player).join(Team).join(League)
    
    if season:
        query = query.filter(PlayerStats.season == season)
    if league_id:
        query = query.filter(Player.league_id == league_id)
    
    top_scorers = query.order_by(desc(PlayerStats.goals)).limit(limit).all()
    
    return [
        {
            "player_name": scorer.player.name,
            "team_name": scorer.player.team.name,
            "league_name": scorer.player.league.name,
            "goals": scorer.goals,
            "assists": scorer.assists,
            "matches_played": scorer.matches_played
        }
        for scorer in top_scorers
    ]

@app.get("/stats/players/top-assists")
async def get_top_assists(
    season: Optional[str] = Query(None, description="Filter by season"),
    league_id: Optional[int] = Query(None, description="Filter by league ID"),
    limit: int = Query(10, description="Number of top assist makers"),
    db: Session = Depends(get_database)
):
    """Get top assist makers."""
    query = db.query(PlayerStats).join(Player).join(Team).join(League)
    
    if season:
        query = query.filter(PlayerStats.season == season)
    if league_id:
        query = query.filter(Player.league_id == league_id)
    
    top_assists = query.order_by(desc(PlayerStats.assists)).limit(limit).all()
    
    return [
        {
            "player_name": assist.player.name,
            "team_name": assist.player.team.name,
            "league_name": assist.player.league.name,
            "assists": assist.assists,
            "goals": assist.goals,
            "key_passes": assist.key_passes
        }
        for assist in top_assists
    ]

# Custom metrics endpoints
@app.get("/metrics", response_model=List[CustomMetricResponse])
async def get_custom_metrics():
    """Get all available custom metrics."""
    # This would typically come from a database or configuration
    # For now, return the default metrics
    default_metrics = [
        {
            "name": "Press Resistance Score",
            "description": "Measures a player's ability to maintain possession under pressure",
            "formula": {"pass_accuracy": 0.3, "dribbles_completed": 0.2, "duels_won": 0.2, "progressive_passes": 0.3}
        },
        {
            "name": "Disruptor Index",
            "description": "Measures a player's defensive impact and disruption ability",
            "formula": {"tackles": 0.3, "interceptions": 0.3, "duels_won": 0.2, "aerial_duels_won": 0.2}
        },
        {
            "name": "Creative Catalyst",
            "description": "Measures a player's creative and playmaking ability",
            "formula": {"key_passes": 0.4, "assists": 0.3, "progressive_passes": 0.2, "dribbles_completed": 0.1}
        },
        {
            "name": "Clinical Finisher",
            "description": "Measures a player's finishing efficiency and clinical ability",
            "formula": {"goals_per_shot": 0.4, "shots_on_target_rate": 0.3, "xG": 0.3}
        }
    ]
    return default_metrics

@app.get("/metrics/{metric_name}/rankings")
async def get_metric_rankings(
    metric_name: str = FastAPIPath(..., description="Metric name"),
    season: Optional[str] = Query(None, description="Filter by season"),
    league_id: Optional[int] = Query(None, description="Filter by league ID"),
    limit: int = Query(20, description="Number of top players"),
    db: Session = Depends(get_database)
):
    """Get player rankings for a specific custom metric."""
    # This would require implementing the metrics engine with database data
    # For now, return a placeholder response
    return {
        "metric": metric_name,
        "message": "Custom metric rankings not yet implemented with database integration",
        "note": "This endpoint will be fully functional once database integration is complete"
    }

# Battle Royale endpoints
@app.get("/battle-royale/themes")
async def get_battle_royale_themes():
    """Get all available Battle Royale themes."""
    themes = [
        {
            "name": "One-Man Army",
            "description": "Players who can single-handedly change games",
            "metrics": ["goals", "assists", "key_passes", "dribbles_completed"]
        },
        {
            "name": "Master of Chaos",
            "description": "Players who disrupt and create unpredictability",
            "metrics": ["tackles", "interceptions", "dribbles_attempted", "key_passes"]
        },
        {
            "name": "Silent Assassin",
            "description": "Efficient players who make the most of limited touches",
            "metrics": ["goals_per_shot", "pass_accuracy", "dribble_success_rate", "shots_on_target_rate"]
        },
        {
            "name": "Iron Wall",
            "description": "Defensive stalwarts who are impossible to get past",
            "metrics": ["tackles", "interceptions", "duels_won", "aerial_duels_won"]
        }
    ]
    return themes

@app.get("/battle-royale/{theme}", response_model=BattleRoyaleResponse)
async def create_battle_royale(
    theme: str = FastAPIPath(..., description="Battle Royale theme"),
    season: Optional[str] = Query(None, description="Filter by season"),
    league_id: Optional[int] = Query(None, description="Filter by league ID"),
    num_players: int = Query(8, description="Number of players in competition"),
    db: Session = Depends(get_database)
):
    """Create a Battle Royale competition."""
    # This would require implementing the Battle Royale system with database data
    # For now, return a placeholder response
    return {
        "theme": theme,
        "description": f"Battle Royale theme: {theme}",
        "players": [],
        "scores": {},
        "winner": None,
        "message": "Battle Royale system not yet implemented with database integration",
        "note": "This endpoint will be fully functional once database integration is complete"
    }

# Data update endpoints
@app.get("/data/update-log")
async def get_update_log(
    limit: int = Query(50, description="Number of recent updates"),
    db: Session = Depends(get_database)
):
    """Get data update log."""
    updates = db.query(DataUpdateLog).order_by(desc(DataUpdateLog.created_at)).limit(limit).all()
    
    return [
        {
            "id": update.id,
            "update_type": update.update_type,
            "league": update.league,
            "season": update.season,
            "records_updated": update.records_updated,
            "status": update.status,
            "error_message": update.error_message,
            "created_at": update.created_at
        }
        for update in updates
    ]

# Search endpoints
@app.get("/search/players")
async def search_players(
    q: str = Query(..., description="Search query"),
    limit: int = Query(20, description="Maximum number of results"),
    db: Session = Depends(get_database)
):
    """Search for players by name."""
    players = db.query(Player).filter(
        Player.name.ilike(f"%{q}%")
    ).limit(limit).all()
    
    return [
        {
            "id": player.id,
            "name": player.name,
            "team_name": player.team.name,
            "league_name": player.league.name,
            "position": player.position,
            "season": player.season
        }
        for player in players
    ]

@app.get("/search/teams")
async def search_teams(
    q: str = Query(..., description="Search query"),
    limit: int = Query(20, description="Maximum number of results"),
    db: Session = Depends(get_database)
):
    """Search for teams by name."""
    teams = db.query(Team).filter(
        Team.name.ilike(f"%{q}%")
    ).limit(limit).all()
    
    return [
        {
            "id": team.id,
            "name": team.name,
            "league_name": team.league.name,
            "season": team.season
        }
        for team in teams
    ]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
