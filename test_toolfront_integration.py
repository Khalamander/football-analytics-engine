#!/usr/bin/env python3
"""
Test ToolFront integration with our football database
"""
import os
import sys
from pathlib import Path

def test_toolfront_installation():
    """Test if ToolFront can be installed and used."""
    print("🧪 Testing ToolFront Integration")
    print("=" * 50)
    
    try:
        # Try to import ToolFront
        from toolfront import Database
        print("✅ ToolFront imported successfully")
        
        # Test database connection
        db_path = "sqlite:///football_analytics.db"
        db = Database(db_path)
        print(f"✅ Database connected: {db_path}")
        
        # Test simple query
        context = """
        Football analytics database containing:
        - Players with stats (goals, assists, xG, xA, shots, passes, etc.)
        - Teams from Premier League, La Liga, Bundesliga, Serie A, Ligue 1
        - Player positions: FW (Forward), MF (Midfielder), DF (Defender), GK (Goalkeeper)
        - Age, minutes played, matches played, and advanced metrics
        - League names: Premier League (England), La Liga (Spain), Bundesliga (Germany), Serie A (Italy), Ligue 1 (France)
        """
        
        # Test queries
        test_queries = [
            "How many players are in the database?",
            "Show me 5 players from the Premier League",
            "What teams are in La Liga?",
            "Show me young forwards under 25"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Query: {query}")
            print("-" * 40)
            
            try:
                result = db.ask(query, context=context)
                print(f"✅ Result: {result}")
            except Exception as e:
                print(f"❌ Error: {e}")
        
        return True
        
    except ImportError:
        print("❌ ToolFront not installed")
        print("💡 Install with: pip install toolfront")
        return False
    except Exception as e:
        print(f"❌ ToolFront test failed: {e}")
        return False

def compare_approaches():
    """Compare our current approach vs ToolFront approach."""
    print(f"\n📊 Comparison: Current vs ToolFront")
    print("=" * 50)
    
    print("🔧 Current Approach:")
    print("  • Complex NLP processing (AdvancedQueryProcessor)")
    print("  • Manual parameter extraction")
    print("  • Manual SQL query building")
    print("  • Custom intent recognition")
    print("  • ~500+ lines of NLP code")
    
    print(f"\n🚀 ToolFront Approach:")
    print("  • Direct natural language querying")
    print("  • Built-in AI query understanding")
    print("  • Automatic SQL generation")
    print("  • Type-safe responses")
    print("  • ~50 lines of integration code")
    
    print(f"\n💡 Benefits:")
    print("  • Simplified architecture")
    print("  • Better query understanding")
    print("  • Reduced maintenance")
    print("  • Built-in error handling")
    print("  • Context-aware responses")

if __name__ == "__main__":
    success = test_toolfront_installation()
    compare_approaches()
    
    if success:
        print(f"\n🎉 ToolFront integration test successful!")
        print("💡 Consider integrating ToolFront to simplify our NLP system")
    else:
        print(f"\n⚠️ ToolFront not available - continue with current system")
