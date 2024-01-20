"""
Database models and schema for the Football Analytics Engine.
Handles SQLite/PostgreSQL database operations.
"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, ForeignKey, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from datetime import datetime
from typing import Optional, List, Dict, Any
import os
try:
    from config import DATABASE_URL, DATABASE_TYPE
except ImportError:
    # Fallback for when running outside the src directory
    DATABASE_URL = "sqlite:///football_analytics.db"
    DATABASE_TYPE = "sqlite"

Base = declarative_base()

class League(Base):
    """League/Competition model."""
    __tablename__ = "leagues"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    country = Column(String(100), nullable=True)
    level = Column(String(50), nullable=True)  # e.g., "1st Tier", "2nd Tier"
    season = Column(String(20), nullable=False, index=True)  # e.g., "2023-2024"
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    teams = relationship("Team", back_populates="league")
    players = relationship("Player", back_populates="league")

class Team(Base):
    """Team model."""
    __tablename__ = "teams"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    fbref_id = Column(String(50), unique=True, nullable=True, index=True)
    league_id = Column(Integer, ForeignKey("leagues.id"), nullable=False)
    season = Column(String(20), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    league = relationship("League", back_populates="teams")
    players = relationship("Player", back_populates="team")
    team_stats = relationship("TeamStats", back_populates="team")

class Player(Base):
    """Player model."""
    __tablename__ = "players"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    fbref_id = Column(String(50), unique=True, nullable=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    league_id = Column(Integer, ForeignKey("leagues.id"), nullable=False)
    position = Column(String(10), nullable=True, index=True)
    age = Column(Integer, nullable=True)
    height = Column(Float, nullable=True)  # in cm
    weight = Column(Float, nullable=True)  # in kg
    nationality = Column(String(50), nullable=True)
    season = Column(String(20), nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="players")
    league = relationship("League", back_populates="players")
    player_stats = relationship("PlayerStats", back_populates="player")

class PlayerStats(Base):
    """Player statistics model."""
    __tablename__ = "player_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.id"), nullable=False)
    season = Column(String(20), nullable=False, index=True)
    
    # Basic Stats
    matches_played = Column(Integer, default=0)
    minutes_played = Column(Integer, default=0)
    goals = Column(Integer, default=0)
    assists = Column(Integer, default=0)
    yellow_cards = Column(Integer, default=0)
    red_cards = Column(Integer, default=0)
    
    # Shooting Stats
    shots = Column(Integer, default=0)
    shots_on_target = Column(Integer, default=0)
    shots_on_target_pct = Column(Float, default=0.0)
    goals_per_shot = Column(Float, default=0.0)
    goals_per_shot_on_target = Column(Float, default=0.0)
    xG = Column(Float, default=0.0)
    xA = Column(Float, default=0.0)
    
    # Passing Stats
    passes_completed = Column(Integer, default=0)
    passes_attempted = Column(Integer, default=0)
    pass_accuracy = Column(Float, default=0.0)
    progressive_passes = Column(Integer, default=0)
    key_passes = Column(Integer, default=0)
    passes_into_final_third = Column(Integer, default=0)
    passes_into_penalty_area = Column(Integer, default=0)
    
    # Defensive Stats
    tackles = Column(Integer, default=0)
    tackles_won = Column(Integer, default=0)
    interceptions = Column(Integer, default=0)
    blocks = Column(Integer, default=0)
    clearances = Column(Integer, default=0)
    
    # Dribbling Stats
    dribbles_attempted = Column(Integer, default=0)
    dribbles_completed = Column(Integer, default=0)
    dribble_success_rate = Column(Float, default=0.0)
    
    # Physical Stats
    duels_won = Column(Integer, default=0)
    duels_attempted = Column(Integer, default=0)
    aerial_duels_won = Column(Integer, default=0)
    aerial_duels_attempted = Column(Integer, default=0)
    fouls_committed = Column(Integer, default=0)
    fouls_drawn = Column(Integer, default=0)
    
    # Advanced Stats
    progressive_carries = Column(Integer, default=0)
    carries_into_final_third = Column(Integer, default=0)
    carries_into_penalty_area = Column(Integer, default=0)
    touches = Column(Integer, default=0)
    touches_in_attacking_third = Column(Integer, default=0)
    touches_in_penalty_area = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    player = relationship("Player", back_populates="player_stats")
    
    # Indexes for common queries
    __table_args__ = (
        Index('idx_player_season', 'player_id', 'season'),
        Index('idx_goals_season', 'goals', 'season'),
        Index('idx_assists_season', 'assists', 'season'),
    )

class TeamStats(Base):
    """Team statistics model."""
    __tablename__ = "team_stats"
    
    id = Column(Integer, primary_key=True, index=True)
    team_id = Column(Integer, ForeignKey("teams.id"), nullable=False)
    season = Column(String(20), nullable=False, index=True)
    
    # Basic Stats
    matches_played = Column(Integer, default=0)
    wins = Column(Integer, default=0)
    draws = Column(Integer, default=0)
    losses = Column(Integer, default=0)
    goals_for = Column(Integer, default=0)
    goals_against = Column(Integer, default=0)
    goal_difference = Column(Integer, default=0)
    points = Column(Integer, default=0)
    
    # Advanced Stats
    possession = Column(Float, default=0.0)
    shots = Column(Integer, default=0)
    shots_on_target = Column(Integer, default=0)
    xG = Column(Float, default=0.0)
    xGA = Column(Float, default=0.0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    team = relationship("Team", back_populates="team_stats")

class DataUpdateLog(Base):
    """Log of data updates."""
    __tablename__ = "data_update_log"
    
    id = Column(Integer, primary_key=True, index=True)
    update_type = Column(String(50), nullable=False)  # e.g., "player_stats", "team_stats"
    league = Column(String(100), nullable=True)
    season = Column(String(20), nullable=True)
    records_updated = Column(Integer, default=0)
    status = Column(String(20), nullable=False)  # "success", "failed", "partial"
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class DatabaseManager:
    """Database manager for handling connections and operations."""
    
    def __init__(self, database_url: str = None):
        self.database_url = database_url or DATABASE_URL
        self.engine = create_engine(self.database_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_tables(self):
        """Create all database tables."""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self):
        """Get a database session."""
        return self.SessionLocal()
    
    def close_session(self, session):
        """Close a database session."""
        session.close()
    
    def test_connection(self) -> bool:
        """Test database connection."""
        try:
            with self.get_session() as session:
                from sqlalchemy import text
                session.execute(text("SELECT 1"))
                return True
        except Exception as e:
            print(f"Database connection failed: {e}")
            return False

# Initialize database manager
db_manager = DatabaseManager()

def create_tables():
    """Create all database tables."""
    db_manager.create_tables()

def get_database():
    """Dependency for FastAPI to get database session."""
    session = db_manager.get_session()
    try:
        yield session
    finally:
        db_manager.close_session(session)
