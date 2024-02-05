#!/usr/bin/env python3
"""
Test script for the complete overhauled system
Tests self-sufficient AI, dynamic data fetching, and automatic visualizations.
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai.self_sufficient_ai_engine import self_sufficient_ai
from data.dynamic_data_manager import data_manager
from visualization.auto_visualizer import auto_visualizer

def test_overhauled_system():
    """Test the complete overhauled system."""
    
    # Set API key
    # Load API key from environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it in your environment")
        return
    os.environ["GEMINI_API_KEY"] = api_key
    
    print("🧪 Testing Complete Overhauled System")
    print("=" * 60)
    
    # Test 1: Data Manager
    print("\n🔍 Test 1: Dynamic Data Manager")
    print("-" * 40)
    
    try:
        # Test data fetching
        test_data = data_manager.get_players_with_filters(limit=5)
        print(f"✅ Data Manager: Fetched {len(test_data)} players")
        
        if test_data:
            sample_player = test_data[0]
            print(f"📝 Sample player: {sample_player.get('player_name', 'Unknown')}")
            print(f"📊 Available fields: {len(sample_player)} fields")
        
        # Test data quality
        quality_report = data_manager.validate_data_quality()
        print(f"📈 Data Quality Score: {quality_report['data_quality_score']:.1f}%")
        
    except Exception as e:
        print(f"❌ Data Manager test failed: {e}")
    
    # Test 2: Visualization Engine
    print("\n🔍 Test 2: Auto Visualization Engine")
    print("-" * 40)
    
    try:
        # Test available chart types
        chart_types = auto_visualizer.get_available_chart_types()
        print(f"✅ Available chart types: {len(chart_types)}")
        print(f"📊 Charts: {', '.join(chart_types)}")
        
        # Test chart creation
        if test_data:
            test_suggestion = {
                'type': 'bar_chart',
                'parameters': {
                    'x_axis': 'player_name',
                    'y_axis': 'goals',
                    'title': 'Test Bar Chart'
                }
            }
            
            fig = auto_visualizer.create_from_suggestion(test_suggestion, test_data)
            if fig:
                print("✅ Chart creation successful")
            else:
                print("⚠️ Chart creation returned None")
        
    except Exception as e:
        print(f"❌ Visualization Engine test failed: {e}")
    
    # Test 3: Self-Sufficient AI Engine
    print("\n🔍 Test 3: Self-Sufficient AI Engine")
    print("-" * 40)
    
    try:
        # Test AI initialization
        print(f"✅ AI Engine initialized: {self_sufficient_ai.enabled}")
        
        # Test queries
        test_queries = [
            "Who are the top 5 goal scorers in the Premier League?",
            "Find players with the best xG to goals ratio",
            "Show me young midfielders under 25 in La Liga"
        ]
        
        for i, query in enumerate(test_queries, 1):
            print(f"\n📝 Test Query {i}: {query}")
            
            try:
                result = self_sufficient_ai.process_query(query)
                
                if result.get('success'):
                    print(f"✅ Query successful")
                    print(f"📊 Data points: {len(result.get('data', []))}")
                    
                    # Check analysis
                    analysis = result.get('analysis', {})
                    if isinstance(analysis, dict):
                        print(f"🤖 Analysis: {len(analysis.get('analysis', ''))} characters")
                        print(f"💡 Insights: {len(analysis.get('insights', []))} insights")
                        print(f"🎯 Recommendations: {len(analysis.get('recommendations', []))} recommendations")
                    
                    # Check visualization
                    viz = result.get('visualization')
                    if viz:
                        print(f"📈 Visualization: Created successfully")
                    else:
                        print(f"⚠️ Visualization: None")
                    
                else:
                    print(f"❌ Query failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"❌ Query test failed: {e}")
    
    except Exception as e:
        print(f"❌ AI Engine test failed: {e}")
    
    # Test 4: End-to-End Integration
    print("\n🔍 Test 4: End-to-End Integration")
    print("-" * 40)
    
    try:
        # Complex query test
        complex_query = "Compare the best and second best playmakers in the Premier League"
        print(f"📝 Complex Query: {complex_query}")
        
        result = self_sufficient_ai.process_query(complex_query)
        
        if result.get('success'):
            print("✅ End-to-end test successful!")
            
            data = result.get('data', [])
            analysis = result.get('analysis', {})
            viz = result.get('visualization')
            
            print(f"📊 Results: {len(data)} players")
            print(f"🤖 Analysis: {'✅' if analysis else '❌'}")
            print(f"📈 Visualization: {'✅' if viz else '❌'}")
            
            # Show sample results
            if data:
                print(f"\n🏆 Sample Results:")
                for i, player in enumerate(data[:2], 1):
                    name = player.get('player_name', 'Unknown')
                    team = player.get('team_name', 'Unknown')
                    assists = player.get('assists', 0)
                    print(f"  {i}. {name} ({team}) - {assists} assists")
        else:
            print(f"❌ End-to-end test failed: {result.get('error', 'Unknown error')}")
    
    except Exception as e:
        print(f"❌ End-to-end test failed: {e}")
    
    print(f"\n🎉 Complete System Test Finished!")
    print("=" * 60)

if __name__ == "__main__":
    test_overhauled_system()
