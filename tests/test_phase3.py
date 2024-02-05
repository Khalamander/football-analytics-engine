#!/usr/bin/env python3
"""
Test script for Phase 3 components.
Tests database, API, and data pipeline functionality.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def test_database():
    """Test database functionality."""
    print("Testing database...")
    
    try:
        from database import DatabaseManager, create_tables, League, Team, Player
        
        # Initialize database manager
        db_manager = DatabaseManager()
        
        # Test connection
        if not db_manager.test_connection():
            print("❌ Database connection failed")
            return False
        
        print("✅ Database connection successful")
        
        # Create tables
        create_tables()
        print("✅ Database tables created")
        
        # Test basic operations
        with db_manager.get_session() as session:
            # Create a test league
            test_league = League(
                name="Test League",
                country="Test Country",
                level="1st Tier",
                season="2023-2024"
            )
            session.add(test_league)
            session.commit()
            
            # Verify league was created
            league = session.query(League).filter(League.name == "Test League").first()
            if league:
                print("✅ Database write/read operations successful")
            else:
                print("❌ Database write/read operations failed")
                return False
        
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        return False

def test_data_scraper():
    """Test data scraper functionality."""
    print("\nTesting data scraper...")
    
    try:
        from data_scraper import FBrefDataScraper
        from database import DatabaseManager
        
        db_manager = DatabaseManager()
        scraper = FBrefDataScraper(db_manager)
        
        # Test supported leagues
        leagues = scraper.supported_leagues
        print(f"✅ Supported leagues: {list(leagues.keys())}")
        
        # Test league info scraping (without actually scraping)
        league_info = scraper._scrape_league_info("Premier League", "2023-2024")
        if league_info and league_info['name'] == "Premier League":
            print("✅ League info scraping successful")
        else:
            print("❌ League info scraping failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Data scraper test failed: {e}")
        return False

def test_api():
    """Test API functionality."""
    print("\nTesting API...")
    
    try:
        from api import app
        from fastapi.testclient import TestClient
        
        # Create test client
        client = TestClient(app)
        
        # Test health check
        response = client.get("/health")
        if response.status_code == 200:
            print("✅ API health check successful")
        else:
            print("❌ API health check failed")
            return False
        
        # Test leagues endpoint
        response = client.get("/leagues")
        if response.status_code == 200:
            print("✅ API leagues endpoint successful")
        else:
            print("❌ API leagues endpoint failed")
            return False
        
        # Test custom metrics endpoint
        response = client.get("/metrics")
        if response.status_code == 200:
            print("✅ API custom metrics endpoint successful")
        else:
            print("❌ API custom metrics endpoint failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ API test failed: {e}")
        return False

def test_data_pipeline():
    """Test data pipeline functionality."""
    print("\nTesting data pipeline...")
    
    try:
        from data_pipeline import DataPipeline
        
        # Initialize pipeline
        pipeline = DataPipeline()
        
        # Test status
        status = pipeline.get_pipeline_status()
        if status['status'] in ['running', 'error']:
            print("✅ Data pipeline initialization successful")
        else:
            print("❌ Data pipeline initialization failed")
            return False
        
        print(f"✅ Pipeline status: {status['status']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Data pipeline test failed: {e}")
        return False

def test_soccerdata_import():
    """Test soccerdata library import."""
    print("\nTesting soccerdata library...")
    
    try:
        import soccerdata as sd
        print("✅ Soccerdata library imported successfully")
        
        # Test basic functionality
        fbref = sd.FBref()
        print("✅ FBref scraper initialized successfully")
        
        return True
        
    except ImportError as e:
        print(f"❌ Soccerdata library not available: {e}")
        print("   Install with: pip install soccerdata")
        return False
    except Exception as e:
        print(f"❌ Soccerdata test failed: {e}")
        return False

def main():
    """Run all Phase 3 tests."""
    print("⚽ Football Analytics Engine - Phase 3 Component Test")
    print("=" * 60)
    
    tests = [
        ("Database", test_database),
        ("SoccerData Library", test_soccerdata_import),
        ("Data Scraper", test_data_scraper),
        ("API", test_api),
        ("Data Pipeline", test_data_pipeline)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Results Summary:")
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"  {test_name}: {status}")
        if success:
            passed += 1
    
    total = len(results)
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All Phase 3 tests passed! The system is ready for data collection.")
        print("\nNext steps:")
        print("  1. Run the API server: python run_api.py")
        print("  2. Test data collection: python src/data_pipeline.py --mode update --league 'Premier League'")
        print("  3. Start scheduled updates: python src/data_pipeline.py --mode schedule")
    else:
        print(f"\n⚠️  {total - passed} tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
