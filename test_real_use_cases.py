#!/usr/bin/env python3
"""
Test real use cases with the overhauled Football Analytics Engine
"""
import os
import sys
import requests
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

def test_api_endpoints():
    """Test API endpoints directly."""
    print("🧪 Testing API Endpoints")
    print("=" * 50)
    
    # Wait for API to be ready
    print("⏳ Checking API health...")
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code == 200:
            print("✅ API is healthy")
        else:
            print("❌ API health check failed")
            return False
    except:
        print("❌ API not responding - make sure it's running")
        return False
    
    # Test different API endpoints
    endpoints_to_test = [
        ("/leagues", "Get all leagues"),
        ("/stats/players?limit=5", "Get 5 players"),
        ("/stats/players?league_id=3&limit=5", "Get 5 Premier League players"),
        ("/stats/players?league_id=4&limit=5", "Get 5 La Liga players"),
        ("/stats/players?position=FW&limit=5", "Get 5 forwards"),
        ("/stats/players?min_age=20&max_age=25&limit=5", "Get 5 players aged 20-25")
    ]
    
    for endpoint, description in endpoints_to_test:
        print(f"\n🔍 {description}")
        print(f"   GET {endpoint}")
        
        try:
            response = requests.get(f"http://localhost:8000{endpoint}", timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                print(f"   ✅ Success: {len(data)} results")
                
                if data and isinstance(data, list):
                    # Show sample results
                    for i, item in enumerate(data[:3], 1):
                        if 'player_name' in item:
                            name = item.get('player_name', 'Unknown')
                            team = item.get('team_name', 'Unknown')
                            league = item.get('league_name', 'Unknown')
                            print(f"     {i}. {name} ({team}, {league})")
                        elif 'name' in item:
                            print(f"     {i}. {item.get('name', 'Unknown')}")
                elif isinstance(data, dict):
                    print(f"     Response: {data}")
            else:
                print(f"   ❌ Error: {response.status_code}")
                
        except Exception as e:
            print(f"   ❌ Exception: {e}")
    
    return True

def test_ai_queries():
    """Test AI queries with real use cases."""
    print(f"\n🤖 Testing AI Queries")
    print("=" * 50)
    
    try:
        from ai.self_sufficient_ai_engine import SelfSufficientAIEngine
        
        # Set API key
        # Load API key from environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it in your environment")
        return
    os.environ["GEMINI_API_KEY"] = api_key
        
        ai_engine = SelfSufficientAIEngine()
        print(f"✅ AI Engine initialized: {ai_engine.enabled}")
        
        # Real use case queries
        real_use_cases = [
            {
                "query": "Show me the top 5 goal scorers in the Premier League",
                "description": "Find top performers in goals"
            },
            {
                "query": "Who are the best young midfielders under 25 in La Liga?",
                "description": "Identify young talent in midfield"
            },
            {
                "query": "Find players with the best xG to goals ratio in Serie A",
                "description": "Analyze finishing efficiency"
            },
            {
                "query": "Compare the best and second best playmakers in the Premier League",
                "description": "Head-to-head comparison of top creators"
            },
            {
                "query": "Show me defenders over 30 with the most tackles in the Bundesliga",
                "description": "Find experienced defensive stalwarts"
            }
        ]
        
        for i, use_case in enumerate(real_use_cases, 1):
            query = use_case["query"]
            description = use_case["description"]
            
            print(f"\n🎯 Use Case {i}: {description}")
            print(f"📝 Query: {query}")
            print("-" * 60)
            
            try:
                result = ai_engine.process_query(query)
                
                if result.get('success'):
                    print("✅ Query successful!")
                    
                    # Show data
                    data = result.get('data', [])
                    print(f"📊 Data points: {len(data)}")
                    
                    if data:
                        # Show teams represented
                        teams = set()
                        leagues = set()
                        for player in data:
                            teams.add(player.get('team_name', 'Unknown'))
                            leagues.add(player.get('league_name', 'Unknown'))
                        
                        print(f"🏟️ Teams: {', '.join(list(teams)[:5])}")
                        print(f"🌍 Leagues: {', '.join(leagues)}")
                        
                        # Show sample players with relevant stats
                        print("🏆 Sample Results:")
                        for j, player in enumerate(data[:3], 1):
                            name = player.get('player_name', 'Unknown')
                            team = player.get('team_name', 'Unknown')
                            league = player.get('league_name', 'Unknown')
                            age = player.get('age', 'Unknown')
                            goals = player.get('goals', 0)
                            assists = player.get('assists', 0)
                            xg = player.get('xG', 0)
                            tackles = player.get('tackles', 0)
                            
                            stats_str = f"Goals: {goals}, Assists: {assists}"
                            if xg > 0:
                                stats_str += f", xG: {xg}"
                            if tackles > 0:
                                stats_str += f", Tackles: {tackles}"
                            
                            print(f"  {j}. {name} ({team}, {league}) - Age: {age}, {stats_str}")
                    
                    # Show AI analysis summary
                    analysis = result.get('analysis', {})
                    if isinstance(analysis, dict) and 'analysis' in analysis:
                        analysis_text = analysis['analysis']
                        print(f"🤖 AI Analysis: {analysis_text[:150]}...")
                        
                        # Show insights
                        insights = analysis.get('insights', [])
                        if insights:
                            print(f"💡 Key Insights:")
                            for insight in insights[:2]:
                                print(f"   • {insight}")
                    
                    # Show visualization status
                    viz = result.get('visualization')
                    if viz:
                        print("📈 Visualization: Created successfully")
                    else:
                        print("📈 Visualization: None")
                    
                else:
                    print(f"❌ Query failed: {result.get('error', 'Unknown error')}")
                    
            except Exception as e:
                print(f"❌ Query failed with exception: {e}")
    
    except Exception as e:
        print(f"❌ AI Engine test failed: {e}")
        import traceback
        traceback.print_exc()

def test_streamlit_app():
    """Test if Streamlit app is accessible."""
    print(f"\n🌐 Testing Streamlit App")
    print("=" * 50)
    
    try:
        response = requests.get("http://localhost:8501", timeout=5)
        if response.status_code == 200:
            print("✅ Streamlit app is accessible")
            print("🌐 Open http://localhost:8501 in your browser")
        else:
            print(f"❌ Streamlit app error: {response.status_code}")
    except Exception as e:
        print(f"❌ Streamlit app not accessible: {e}")
        print("💡 Make sure to run: streamlit run src/app_overhauled.py --server.port 8501")

def main():
    """Run all tests."""
    print("🚀 Testing Overhauled Football Analytics Engine")
    print("=" * 60)
    
    # Test API endpoints
    api_success = test_api_endpoints()
    
    if api_success:
        # Test AI queries
        test_ai_queries()
        
        # Test Streamlit app
        test_streamlit_app()
    
    print(f"\n🎉 Testing Complete!")
    print("=" * 60)
    print("💡 To use the system:")
    print("   1. API: http://localhost:8000")
    print("   2. Streamlit: http://localhost:8501")
    print("   3. API Docs: http://localhost:8000/docs")

if __name__ == "__main__":
    main()
