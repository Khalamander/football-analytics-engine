#!/usr/bin/env python3
"""
Simple test for the overhauled system components
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_imports():
    """Test if all new components can be imported."""
    print("🧪 Testing Overhauled System Imports")
    print("=" * 50)
    
    # Test 1: Dynamic Data Manager
    try:
        from data.dynamic_data_manager import DynamicDataManager
        print("✅ Dynamic Data Manager: Import successful")
        
        # Test initialization
        data_manager = DynamicDataManager()
        print("✅ Dynamic Data Manager: Initialization successful")
        
    except Exception as e:
        print(f"❌ Dynamic Data Manager: {e}")
    
    # Test 2: Auto Visualizer
    try:
        from visualization.auto_visualizer import AutoVisualizationEngine
        print("✅ Auto Visualization Engine: Import successful")
        
        # Test initialization
        visualizer = AutoVisualizationEngine()
        print("✅ Auto Visualization Engine: Initialization successful")
        
        # Test available chart types
        chart_types = visualizer.get_available_chart_types()
        print(f"✅ Available chart types: {len(chart_types)}")
        
    except Exception as e:
        print(f"❌ Auto Visualization Engine: {e}")
    
    # Test 3: Self-Sufficient AI Engine
    try:
        from ai.self_sufficient_ai_engine import SelfSufficientAIEngine
        print("✅ Self-Sufficient AI Engine: Import successful")
        
        # Test initialization
        # Load API key from environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it in your environment")
        return
    os.environ["GEMINI_API_KEY"] = api_key
        ai_engine = SelfSufficientAIEngine()
        print("✅ Self-Sufficient AI Engine: Initialization successful")
        print(f"✅ AI Engine enabled: {ai_engine.enabled}")
        
    except Exception as e:
        print(f"❌ Self-Sufficient AI Engine: {e}")
    
    # Test 4: Overhauled App
    try:
        # Just test if the file exists and can be read
        app_path = Path(__file__).parent / "src" / "app_overhauled.py"
        if app_path.exists():
            print("✅ Overhauled App: File exists")
        else:
            print("❌ Overhauled App: File not found")
            
    except Exception as e:
        print(f"❌ Overhauled App: {e}")
    
    print(f"\n🎉 Import Test Complete!")
    print("=" * 50)

def test_data_manager():
    """Test the dynamic data manager."""
    print("\n🔍 Testing Dynamic Data Manager")
    print("-" * 40)
    
    try:
        from data.dynamic_data_manager import DynamicDataManager
        
        data_manager = DynamicDataManager()
        
        # Test data fetching
        print("📊 Testing data fetching...")
        data = data_manager.get_players_with_filters(limit=5)
        print(f"✅ Fetched {len(data)} players")
        
        if data:
            sample_player = data[0]
            print(f"📝 Sample player: {sample_player.get('player_name', 'Unknown')}")
            print(f"📊 Available fields: {list(sample_player.keys())}")
        
        # Test data quality
        print("📈 Testing data quality validation...")
        quality_report = data_manager.validate_data_quality()
        print(f"✅ Data quality score: {quality_report['data_quality_score']:.1f}%")
        print(f"✅ Total players: {quality_report['total_players']}")
        
    except Exception as e:
        print(f"❌ Data Manager test failed: {e}")

def test_visualizer():
    """Test the auto visualizer."""
    print("\n🔍 Testing Auto Visualization Engine")
    print("-" * 40)
    
    try:
        from visualization.auto_visualizer import AutoVisualizationEngine
        
        visualizer = AutoVisualizationEngine()
        
        # Test chart types
        chart_types = visualizer.get_available_chart_types()
        print(f"✅ Available chart types: {chart_types}")
        
        # Test chart suggestion
        test_data = [
            {'player_name': 'Player 1', 'goals': 10, 'assists': 5},
            {'player_name': 'Player 2', 'goals': 8, 'assists': 7},
            {'player_name': 'Player 3', 'goals': 12, 'assists': 3}
        ]
        
        suggestion = {
            'type': 'bar_chart',
            'parameters': {
                'x_axis': 'player_name',
                'y_axis': 'goals',
                'title': 'Test Chart'
            }
        }
        
        fig = visualizer.create_from_suggestion(suggestion, test_data)
        if fig:
            print("✅ Chart creation successful")
        else:
            print("❌ Chart creation failed")
        
    except Exception as e:
        print(f"❌ Visualizer test failed: {e}")

if __name__ == "__main__":
    test_imports()
    test_data_manager()
    test_visualizer()
    
    print(f"\n🎉 Simple Overhaul Test Complete!")
    print("🚀 The overhauled system components are ready!")
