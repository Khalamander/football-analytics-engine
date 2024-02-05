#!/usr/bin/env python3
"""
Test script for the Football Analytics Engine.
Verifies all components work together correctly.
"""
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / "src"))

def test_imports():
    """Test that all modules can be imported."""
    print("Testing imports...")
    
    try:
        from data_processor import DataProcessor
        print("✅ DataProcessor imported successfully")
    except Exception as e:
        print(f"❌ DataProcessor import failed: {e}")
        return False
    
    try:
        from metrics_engine import CustomMetricsEngine
        print("✅ CustomMetricsEngine imported successfully")
    except Exception as e:
        print(f"❌ CustomMetricsEngine import failed: {e}")
        return False
    
    try:
        from visualizer import FootballVisualizer
        print("✅ FootballVisualizer imported successfully")
    except Exception as e:
        print(f"❌ FootballVisualizer import failed: {e}")
        return False
    
    try:
        from battle_royale import BattleRoyaleSystem
        print("✅ BattleRoyaleSystem imported successfully")
    except Exception as e:
        print(f"❌ BattleRoyaleSystem import failed: {e}")
        return False
    
    return True

def test_data_processing():
    """Test data processing functionality."""
    print("\nTesting data processing...")
    
    try:
        from data_processor import DataProcessor
        
        processor = DataProcessor()
        data = processor.create_sample_data()
        
        print(f"✅ Sample data created: {len(data)} players")
        print(f"   Columns: {list(data.columns)}")
        print(f"   Leagues: {data['league'].unique()}")
        print(f"   Positions: {data['position'].unique()}")
        
        return data
    except Exception as e:
        print(f"❌ Data processing failed: {e}")
        return None

def test_metrics_engine(data):
    """Test custom metrics engine."""
    print("\nTesting metrics engine...")
    
    try:
        from metrics_engine import CustomMetricsEngine
        
        engine = CustomMetricsEngine(data)
        
        # Test existing metrics
        metrics = engine.list_metrics()
        print(f"✅ Metrics engine initialized with {len(metrics)} metrics")
        
        # Test metric calculation
        press_resistance = engine.calculate_metric("Press Resistance Score")
        print(f"✅ Press Resistance Score calculated for {len(press_resistance)} players")
        
        # Test ranking
        ranking = engine.rank_players("Press Resistance Score")
        print(f"✅ Player ranking generated: {len(ranking)} players")
        
        return engine
    except Exception as e:
        print(f"❌ Metrics engine failed: {e}")
        return None

def test_visualizer(data):
    """Test visualization functionality."""
    print("\nTesting visualizer...")
    
    try:
        from visualizer import FootballVisualizer
        
        visualizer = FootballVisualizer(data)
        
        # Test with sample players
        test_players = data['player_name'].head(4).tolist()
        test_metrics = ['goals', 'assists', 'key_passes', 'dribbles_completed']
        
        # Test radar chart
        radar_fig = visualizer.create_radar_chart(test_players, test_metrics, "Test Radar Chart")
        print("✅ Radar chart created successfully")
        
        # Test bar chart
        bar_fig = visualizer.create_bar_chart(test_players, 'goals', "Test Bar Chart")
        print("✅ Bar chart created successfully")
        
        # Test scatter plot
        scatter_fig = visualizer.create_scatter_plot('goals', 'assists', 'shots', "Test Scatter Plot")
        print("✅ Scatter plot created successfully")
        
        return visualizer
    except Exception as e:
        print(f"❌ Visualizer failed: {e}")
        return None

def test_battle_royale(data, metrics_engine, visualizer):
    """Test Battle Royale system."""
    print("\nTesting Battle Royale system...")
    
    try:
        from battle_royale import BattleRoyaleSystem
        
        battle_royale = BattleRoyaleSystem(data, metrics_engine, visualizer)
        
        # Test theme listing
        themes = battle_royale.list_themes()
        print(f"✅ Battle Royale initialized with {len(themes)} themes")
        
        # Test creating a Battle Royale
        one_man_army = battle_royale.create_battle_royale("One-Man Army", top_n=6)
        print(f"✅ One-Man Army Battle Royale created with {len(one_man_army['players'])} players")
        print(f"   Winner: {one_man_army['bracket']['winner']}")
        
        return battle_royale
    except Exception as e:
        print(f"❌ Battle Royale system failed: {e}")
        return None

def main():
    """Run all tests."""
    print("⚽ Football Analytics Engine - Component Test")
    print("=" * 50)
    
    # Test imports
    if not test_imports():
        print("\n❌ Import tests failed. Please check dependencies.")
        return False
    
    # Test data processing
    data = test_data_processing()
    if data is None:
        print("\n❌ Data processing tests failed.")
        return False
    
    # Test metrics engine
    metrics_engine = test_metrics_engine(data)
    if metrics_engine is None:
        print("\n❌ Metrics engine tests failed.")
        return False
    
    # Test visualizer
    visualizer = test_visualizer(data)
    if visualizer is None:
        print("\n❌ Visualizer tests failed.")
        return False
    
    # Test Battle Royale system
    battle_royale = test_battle_royale(data, metrics_engine, visualizer)
    if battle_royale is None:
        print("\n❌ Battle Royale system tests failed.")
        return False
    
    print("\n" + "=" * 50)
    print("🎉 All tests passed! The Football Analytics Engine is ready to use.")
    print("\nTo run the application:")
    print("  python run_app.py")
    print("  or")
    print("  streamlit run src/app.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
