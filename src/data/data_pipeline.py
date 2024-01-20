"""
Data pipeline for automated data collection and updates.
Orchestrates scraping, processing, and database updates.
"""
import schedule
import time
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any
import argparse

from models.database import DatabaseManager, create_tables
from .data_scraper import FBrefDataScraper
from config import SUPPORTED_LEAGUES

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class DataPipeline:
    """Main data pipeline for automated data collection."""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.scraper = FBrefDataScraper(self.db_manager)
        self.current_season = "2023-2024"
        
        # Initialize database
        self._initialize_database()
    
    def _initialize_database(self):
        """Initialize database tables."""
        try:
            create_tables()
            logger.info("Database tables initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing database: {str(e)}")
            raise
    
    def update_league_data(self, league_name: str, season: str = None) -> bool:
        """Update data for a specific league."""
        try:
            logger.info(f"Starting data update for {league_name} - {season or self.current_season}")
            
            # Scrape data
            data = self.scraper.scrape_league_data(league_name, season)
            
            if not data:
                logger.warning(f"No data scraped for {league_name}")
                return False
            
            # Save to database
            success = self.scraper.save_to_database(data)
            
            if success:
                logger.info(f"Successfully updated data for {league_name}")
            else:
                logger.error(f"Failed to save data for {league_name}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error updating {league_name}: {str(e)}")
            return False
    
    def update_all_leagues(self, season: str = None) -> Dict[str, bool]:
        """Update data for all supported leagues."""
        season = season or self.current_season
        results = {}
        
        logger.info(f"Starting data update for all leagues - {season}")
        
        for league_name in SUPPORTED_LEAGUES.keys():
            logger.info(f"Updating {league_name}...")
            success = self.update_league_data(league_name, season)
            results[league_name] = success
            
            # Add delay between leagues to be respectful
            time.sleep(5)
        
        # Log summary
        successful = sum(1 for success in results.values() if success)
        total = len(results)
        logger.info(f"Data update completed: {successful}/{total} leagues successful")
        
        return results
    
    def update_current_season(self) -> Dict[str, bool]:
        """Update data for current season."""
        return self.update_all_leagues(self.current_season)
    
    def update_historical_data(self, seasons: List[str]) -> Dict[str, Dict[str, bool]]:
        """Update data for multiple historical seasons."""
        results = {}
        
        for season in seasons:
            logger.info(f"Updating historical data for {season}")
            results[season] = self.update_all_leagues(season)
            
            # Add delay between seasons
            time.sleep(10)
        
        return results
    
    def run_scheduled_update(self):
        """Run scheduled data update (typically daily)."""
        logger.info("Running scheduled data update")
        
        try:
            # Update current season data
            results = self.update_current_season()
            
            # Log results
            successful_leagues = [league for league, success in results.items() if success]
            failed_leagues = [league for league, success in results.items() if not success]
            
            if successful_leagues:
                logger.info(f"Successfully updated: {', '.join(successful_leagues)}")
            
            if failed_leagues:
                logger.warning(f"Failed to update: {', '.join(failed_leagues)}")
            
        except Exception as e:
            logger.error(f"Error in scheduled update: {str(e)}")
    
    def start_scheduler(self):
        """Start the scheduled data updates."""
        # Schedule daily updates at 2 AM
        schedule.every().day.at("02:00").do(self.run_scheduled_update)
        
        # Schedule weekly full updates on Sundays at 3 AM
        schedule.every().sunday.at("03:00").do(self.update_current_season)
        
        logger.info("Data pipeline scheduler started")
        logger.info("Daily updates scheduled at 02:00")
        logger.info("Weekly full updates scheduled on Sundays at 03:00")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute
    
    def get_pipeline_status(self) -> Dict[str, Any]:
        """Get current pipeline status."""
        try:
            with self.db_manager.get_session() as session:
                # Get latest update log
                from models.database import DataUpdateLog
                latest_update = session.query(DataUpdateLog).order_by(
                    DataUpdateLog.created_at.desc()
                ).first()
                
                # Get data counts
                from models.database import League, Team, Player, PlayerStats
                league_count = session.query(League).count()
                team_count = session.query(Team).count()
                player_count = session.query(Player).count()
                stats_count = session.query(PlayerStats).count()
                
                return {
                    "status": "running",
                    "database_connected": self.db_manager.test_connection(),
                    "latest_update": {
                        "type": latest_update.update_type if latest_update else None,
                        "league": latest_update.league if latest_update else None,
                        "season": latest_update.season if latest_update else None,
                        "status": latest_update.status if latest_update else None,
                        "timestamp": latest_update.created_at if latest_update else None
                    },
                    "data_counts": {
                        "leagues": league_count,
                        "teams": team_count,
                        "players": player_count,
                        "player_stats": stats_count
                    }
                }
                
        except Exception as e:
            logger.error(f"Error getting pipeline status: {str(e)}")
            return {
                "status": "error",
                "error": str(e)
            }

def main():
    """Main function for command-line usage."""
    parser = argparse.ArgumentParser(description="Football Analytics Engine Data Pipeline")
    parser.add_argument("--mode", choices=["update", "schedule", "status"], 
                       default="update", help="Pipeline mode")
    parser.add_argument("--league", help="Specific league to update")
    parser.add_argument("--season", help="Specific season to update")
    parser.add_argument("--all-leagues", action="store_true", 
                       help="Update all supported leagues")
    parser.add_argument("--historical", nargs="+", 
                       help="Update historical seasons (e.g., 2022-2023 2021-2022)")
    
    args = parser.parse_args()
    
    pipeline = DataPipeline()
    
    if args.mode == "update":
        if args.league:
            # Update specific league
            success = pipeline.update_league_data(args.league, args.season)
            print(f"Update {'successful' if success else 'failed'}")
        
        elif args.all_leagues:
            # Update all leagues
            results = pipeline.update_all_leagues(args.season)
            successful = sum(1 for success in results.values() if success)
            total = len(results)
            print(f"Updated {successful}/{total} leagues successfully")
        
        elif args.historical:
            # Update historical data
            results = pipeline.update_historical_data(args.historical)
            for season, league_results in results.items():
                successful = sum(1 for success in league_results.values() if success)
                total = len(league_results)
                print(f"{season}: {successful}/{total} leagues successful")
        
        else:
            print("Please specify --league, --all-leagues, or --historical")
    
    elif args.mode == "schedule":
        # Start scheduler
        print("Starting data pipeline scheduler...")
        pipeline.start_scheduler()
    
    elif args.mode == "status":
        # Get status
        status = pipeline.get_pipeline_status()
        print(f"Pipeline Status: {status['status']}")
        print(f"Database Connected: {status.get('database_connected', False)}")
        
        if 'data_counts' in status:
            counts = status['data_counts']
            print(f"Data Counts:")
            print(f"  Leagues: {counts['leagues']}")
            print(f"  Teams: {counts['teams']}")
            print(f"  Players: {counts['players']}")
            print(f"  Player Stats: {counts['player_stats']}")
        
        if 'latest_update' in status and status['latest_update']['type']:
            update = status['latest_update']
            print(f"Latest Update:")
            print(f"  Type: {update['type']}")
            print(f"  League: {update['league']}")
            print(f"  Season: {update['season']}")
            print(f"  Status: {update['status']}")
            print(f"  Timestamp: {update['timestamp']}")

if __name__ == "__main__":
    main()
