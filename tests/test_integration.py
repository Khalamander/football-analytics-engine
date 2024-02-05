#!/usr/bin/env python3
"""
Test script for API integration with Streamlit app.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def test_api_client():
    """Test API client functionality."""
    print("Testing API client...")
    
    try:
        from api_client import api_client
        
        # Test health check
        if api_client.health_check():
            print("✅ API client health check successful")
        else:
            print("❌ API client health check failed")
            return False
        
        # Test getting leagues
        leagues = api_client.get_leagues()
        print(f"✅ Retrieved {len(leagues)} leagues")
        
        # Test getting players
        players = api_client.get_players(limit=10)
        print(f"✅ Retrieved {len(players)} players")
        
        # Test getting player stats
        stats = api_client.get_player_stats(limit=10)
        print(f"✅ Retrieved {len(stats)} player stats")
        
        return True
        
    except Exception as e:
        print(f"❌ API client test failed: {e}")
        return False

def test_streamlit_imports():
    """Test that Streamlit app can import all modules."""
    print("\nTesting Streamlit app imports...")
    
    try:
        # Test importing the main app
        import app
        print("✅ Main app imports successfully")
        
        # Test importing API client
        from api_client import api_client
        print("✅ API client imports successfully")
        
        # Test importing other modules
        from data_processor import DataProcessor
        from metrics_engine import CustomMetricsEngine
        from visualizer import FootballVisualizer
        from battle_royale import BattleRoyaleSystem
        print("✅ All modules import successfully")
        
        return True
        
    except Exception as e:
        print(f"❌ Streamlit app import test failed: {e}")
        return False

def main():
    """Run integration tests."""
    print("⚽ Football Analytics Engine - Integration Test")
    print("=" * 50)
    
    tests = [
        ("Streamlit Imports", test_streamlit_imports),
        ("API Client", test_api_client)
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
    print("\n" + "=" * 50)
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
        print("\n🎉 All integration tests passed! The app is ready to use with the API.")
        print("\nNext steps:")
        print("  1. Start the API server: python run_api.py")
        print("  2. Start the Streamlit app: python run_app.py")
        print("  3. Load some data: python src/data_pipeline.py --mode update --league 'Premier League'")
    else:
        print(f"\n⚠️  {total - passed} tests failed. Please check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
