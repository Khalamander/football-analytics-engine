"""
Football Analytics Engine - Main Streamlit Application
Phase 2: Core Tool - The GUI
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import numpy as np
from pathlib import Path
import sys

# Add src to path for imports
sys.path.append(str(Path(__file__).parent))

from config import *
from data.data_processor import DataProcessor
from metrics_engine import CustomMetricsEngine
from visualization.visualizer import FootballVisualizer
from battle_royale import BattleRoyaleSystem
from core.api_client import api_client
from ai.ai_engine import AIQueryEngine
from ai.enhanced_ai_engine import EnhancedAIEngine
from ai.enhanced_ai_engine_v2 import EnhancedAIEngineV2
from ai.nlp_backend import QueryProcessor
from ai.advanced_nlp_backend import AdvancedQueryProcessor
from visualization.advanced_visualizer import AdvancedFootballVisualizer

# Page configuration
st.set_page_config(
    page_title="Football Analytics Engine",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        margin-bottom: 2rem;
        color: #1f77b4;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 0.5rem 0;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
</style>
""", unsafe_allow_html=True)

def get_dataframe():
    """Helper function to get data as DataFrame."""
    try:
        # First try to get the stored DataFrame
        if hasattr(st.session_state, 'data_df') and st.session_state.data_df is not None:
            return st.session_state.data_df
        
        # Fallback to converting from list
        if not hasattr(st.session_state, 'data') or st.session_state.data is None:
            return None
        if isinstance(st.session_state.data, pd.DataFrame):
            return st.session_state.data
        elif isinstance(st.session_state.data, list):
            return pd.DataFrame(st.session_state.data)
        else:
            return None
    except:
        return None

def main():
    """Main application function."""
    
    # Header
    st.markdown('<h1 class="main-header">⚽ Football Analytics Engine</h1>', unsafe_allow_html=True)
    st.markdown("---")
    
    # Initialize session state
    if 'data' not in st.session_state:
        st.session_state.data = None
    if 'metrics_engine' not in st.session_state:
        st.session_state.metrics_engine = None
    if 'visualizer' not in st.session_state:
        st.session_state.visualizer = None
    if 'battle_royale' not in st.session_state:
        st.session_state.battle_royale = None
    if 'api_connected' not in st.session_state:
        st.session_state.api_connected = False
    if 'available_seasons' not in st.session_state:
        st.session_state.available_seasons = []
    if 'available_leagues' not in st.session_state:
        st.session_state.available_leagues = []
    
    # Sidebar
    with st.sidebar:
        st.header("🎯 Navigation")
        
        # Main navigation
        page = st.selectbox(
            "Choose Analysis Type",
            ["🤖 AI Query", "📊 Player Comparison", "🏆 Battle Royale", "📈 Custom Metrics", "🔍 Data Explorer", "🎨 Advanced Visualizations"]
        )
        
        st.markdown("---")
        
        # Data loading section
        st.header("📁 Data Management")
        
        # Check API connection
        if st.button("🔌 Check API Connection"):
            with st.spinner("Checking API connection..."):
                if api_client.health_check():
                    st.session_state.api_connected = True
                    st.session_state.available_seasons = api_client.get_available_seasons()
                    st.session_state.available_leagues = api_client.get_available_leagues()
                    st.success("✅ API connected successfully!")
                else:
                    st.session_state.api_connected = False
                    st.error("❌ Cannot connect to API. Please start the API server with: `python run_api.py`")
        
        # API connection status
        if st.session_state.api_connected:
            st.success("🟢 API Connected")
            
            # Data source selection
            data_source = st.radio(
                "Choose Data Source",
                ["🌐 Live Data (API)", "📊 Sample Data"],
                help="Live data comes from the database via API, sample data is for testing"
            )
            
            if data_source == "🌐 Live Data (API)":
                # Season selection
                if st.session_state.available_seasons:
                    selected_season = st.selectbox(
                        "Select Season",
                        st.session_state.available_seasons,
                        help="Choose the season to analyze"
                    )
                else:
                    selected_season = None
                    st.warning("No seasons available. Please check if data has been loaded.")
                
                # League selection
                if st.session_state.available_leagues:
                    league_options = {f"{league['name']} ({league['season']})": league['id'] 
                                    for league in st.session_state.available_leagues}
                    selected_league = st.selectbox(
                        "Select League (Optional)",
                        ["All Leagues"] + list(league_options.keys()),
                        help="Filter by specific league or analyze all"
                    )
                    league_id = league_options.get(selected_league) if selected_league != "All Leagues" else None
                else:
                    league_id = None
                    st.warning("No leagues available. Please check if data has been loaded.")
                
                # Load data button
                if st.button("📥 Load Live Data", type="primary"):
                    with st.spinner("Loading live data from API..."):
                        try:
                            # Get player stats data
                            player_stats = api_client.get_player_stats(
                                season=selected_season,
                                league_id=league_id,
                                limit=1000
                            )
                            
                            if player_stats:
                                # Convert to DataFrame
                                df = pd.DataFrame(player_stats)
                                
                                # Rename columns to match expected format
                                if 'dribble_success_rate_calc' in df.columns:
                                    df['dribble_success_rate'] = df['dribble_success_rate_calc']
                                
                                # Store both DataFrame and list of dictionaries for compatibility
                                st.session_state.data = df.to_dict('records')
                                st.session_state.data_df = df  # Store DataFrame separately
                                
                                # Initialize components with DataFrame
                                st.session_state.metrics_engine = CustomMetricsEngine(df)
                                st.session_state.visualizer = FootballVisualizer(df)
                                st.session_state.battle_royale = BattleRoyaleSystem(
                                    df, 
                                    st.session_state.metrics_engine, 
                                    st.session_state.visualizer
                                )
                                st.success(f"✅ Loaded {len(df)} player records from API!")
                            else:
                                st.warning("No data found. Please check if data has been loaded into the database.")
                                
                        except Exception as e:
                            st.error(f"Error loading data from API: {str(e)}")
            
            else:  # Sample data
                if st.button("📊 Load Sample Data"):
                    with st.spinner("Loading sample data..."):
                        data_processor = DataProcessor()
                        sample_data = data_processor.create_sample_data()
                        
                        # Convert to DataFrame if needed
                        if isinstance(sample_data, pd.DataFrame):
                            df = sample_data
                        else:
                            df = pd.DataFrame(sample_data)
                        
                        # Store both formats
                        st.session_state.data = df.to_dict('records')
                        st.session_state.data_df = df
                        
                        # Initialize components with DataFrame
                        st.session_state.metrics_engine = CustomMetricsEngine(df)
                        st.session_state.visualizer = FootballVisualizer(df)
                        st.session_state.battle_royale = BattleRoyaleSystem(
                            df, 
                            st.session_state.metrics_engine, 
                            st.session_state.visualizer
                        )
                        st.success("Sample data loaded successfully!")
        
        else:
            st.warning("⚠️ API not connected. Please check API connection first.")
            
            # Fallback to sample data
            if st.button("📊 Load Sample Data (Fallback)"):
                with st.spinner("Loading sample data..."):
                    data_processor = DataProcessor()
                    sample_data = data_processor.create_sample_data()
                    # Ensure data is in list format
                    if isinstance(sample_data, pd.DataFrame):
                        st.session_state.data = sample_data.to_dict('records')
                    else:
                        st.session_state.data = sample_data
                    st.session_state.metrics_engine = CustomMetricsEngine(st.session_state.data)
                    st.session_state.visualizer = FootballVisualizer(st.session_state.data)
                    st.session_state.battle_royale = BattleRoyaleSystem(
                        st.session_state.data, 
                        st.session_state.metrics_engine, 
                        st.session_state.visualizer
                    )
                    st.success("Sample data loaded successfully!")
        
        # Data info
        if st.session_state.data is not None:
            st.markdown("---")
            st.header("📋 Data Info")
            df = get_dataframe()
            if df is not None:
                st.write(f"**Players:** {len(df)}")
                st.write(f"**Columns:** {len(df.columns)}")
            else:
                st.write(f"**Players:** {len(st.session_state.data)}")
                st.write(f"**Data Type:** {type(st.session_state.data)}")
            
            # Show league info if available
            df = get_dataframe()
            if df is not None and 'league_name' in df.columns:
                leagues = df['league_name'].nunique()
                st.write(f"**Leagues:** {leagues}")
            
            # Show position info if available
            if df is not None and 'position' in df.columns:
                positions = df['position'].nunique()
                st.write(f"**Positions:** {positions}")
            
            # Show season info if available
            if df is not None and 'season' in df.columns:
                seasons = df['season'].nunique()
                st.write(f"**Seasons:** {seasons}")
    
    # Main content area
    if st.session_state.data is None:
        st.info("👈 Please load data using the sidebar to get started!")
        return
    
    # Debug: Check data format
    if hasattr(st.session_state, 'data') and st.session_state.data is not None:
        st.sidebar.write(f"Data type: {type(st.session_state.data)}")
        if isinstance(st.session_state.data, list):
            st.sidebar.write(f"Data length: {len(st.session_state.data)}")
        elif hasattr(st.session_state.data, 'shape'):
            st.sidebar.write(f"Data shape: {st.session_state.data.shape}")
    
    # Route to appropriate page
    if page == "🤖 AI Query":
        ai_query_page()
    elif page == "📊 Player Comparison":
        player_comparison_page()
    elif page == "🏆 Battle Royale":
        battle_royale_page()
    elif page == "📈 Custom Metrics":
        custom_metrics_page()
    elif page == "🔍 Data Explorer":
        data_explorer_page()
    elif page == "🎨 Advanced Visualizations":
        advanced_visualizations_page()

def ai_query_page():
    """AI-powered natural language query page."""
    st.header("🤖 Advanced AI Query Interface")
    st.markdown("Ask sophisticated questions about football data in natural language!")
    
    # Initialize AI components
    if 'ai_engine' not in st.session_state:
        st.session_state.ai_engine = EnhancedAIEngineV2()
    if 'query_processor' not in st.session_state:
        st.session_state.query_processor = AdvancedQueryProcessor()
    if 'advanced_visualizer' not in st.session_state:
        st.session_state.advanced_visualizer = AdvancedFootballVisualizer()
    
    # Check if AI is enabled
    if not hasattr(st.session_state.ai_engine, 'enabled') or not st.session_state.ai_engine.enabled:
        st.error("🚫 AI features are disabled. Please set the GEMINI_API_KEY environment variable.")
        st.info("To enable AI features:\n1. Get a Google Gemini API key from https://makersuite.google.com/app/apikey\n2. Set the environment variable: `export GEMINI_API_KEY=your_key_here`\n3. Restart the application")
        return
    
    # Example queries
    st.subheader("💡 Example Queries")
    
    # Create tabs for different types of queries
    tab1, tab2, tab3, tab4 = st.tabs(["🔍 Basic Queries", "📊 Advanced Analytics", "📈 Visualizations", "🧠 AI Insights"])
    
    with tab1:
        basic_queries = [
            "Who are the top 5 goal scorers in the Premier League?",
            "Show me the best defensive midfielders under 25",
            "Compare Messi and Ronaldo's stats",
            "Which teams have the highest possession percentage?"
        ]
        
        col1, col2 = st.columns(2)
        with col1:
            for i, query in enumerate(basic_queries[:2]):
                if st.button(f"💬 {query}", key=f"basic_{i}"):
                    st.session_state.query_input = query
        
        with col2:
            for i, query in enumerate(basic_queries[2:]):
                if st.button(f"💬 {query}", key=f"basic_{i+2}"):
                    st.session_state.query_input = query
    
    with tab2:
        advanced_queries = [
            "Show me the most progressive midfielders in La Liga",
            "Find players with the best xG to goals ratio",
            "Which teams have the strongest defensive record?",
            "Analyze the performance trends of young players"
        ]
        
        col1, col2 = st.columns(2)
        with col1:
            for i, query in enumerate(advanced_queries[:2]):
                if st.button(f"💬 {query}", key=f"advanced_{i}"):
                    st.session_state.query_input = query
        
        with col2:
            for i, query in enumerate(advanced_queries[2:]):
                if st.button(f"💬 {query}", key=f"advanced_{i+2}"):
                    st.session_state.query_input = query
    
    with tab3:
        viz_queries = [
            "Create a radar chart for the top 3 strikers",
            "Show me a heatmap comparing Premier League teams",
            "Generate a network visualization of player connections",
            "Create a formation heatmap for Manchester City"
        ]
        
        col1, col2 = st.columns(2)
        with col1:
            for i, query in enumerate(viz_queries[:2]):
                if st.button(f"💬 {query}", key=f"viz_{i}"):
                    st.session_state.query_input = query
        
        with col2:
            for i, query in enumerate(viz_queries[2:]):
                if st.button(f"💬 {query}", key=f"viz_{i+2}"):
                    st.session_state.query_input = query
    
    with tab4:
        insight_queries = [
            "Generate insights about the top goal scorers",
            "What patterns do you see in the data?",
            "Recommend players to watch this season",
            "Analyze the competitive balance in European leagues"
        ]
        
        col1, col2 = st.columns(2)
        with col1:
            for i, query in enumerate(insight_queries[:2]):
                if st.button(f"💬 {query}", key=f"insight_{i}"):
                    st.session_state.query_input = query
        
        with col2:
            for i, query in enumerate(insight_queries[2:]):
                if st.button(f"💬 {query}", key=f"insight_{i+2}"):
                    st.session_state.query_input = query
    
    
    st.markdown("---")
    
    # Query input
    query = st.text_input(
        "Ask your question:",
        value=st.session_state.get('query_input', ''),
        placeholder="e.g., Who are the top goal scorers in La Liga?",
        help="Ask any question about football data in natural language"
    )
    
    if st.button("🔍 Analyze", type="primary"):
        if query.strip():
            with st.spinner("🤖 AI is analyzing your query..."):
                # Process the query
                result = st.session_state.ai_engine.process_query(query)
                
                if result.get("success"):
                    # Display results
                    st.success("✅ Query processed successfully!")
                    
                    # Show AI analysis if available
                    if "analysis" in result:
                        analysis = result['analysis']
                        
                        # Handle different analysis formats
                        if isinstance(analysis, dict):
                            # Format structured analysis
                            st.markdown("**🤖 AI Analysis:**")
                            
                            # Main analysis
                            if 'analysis' in analysis:
                                st.markdown(f"**📝 Analysis:**\n{analysis['analysis']}")
                            
                            # Insights
                            if 'insights' in analysis and analysis['insights']:
                                st.markdown("**💡 Key Insights:**")
                                for insight in analysis['insights']:
                                    st.markdown(f"• {insight}")
                            
                            # Recommendations
                            if 'recommendations' in analysis and analysis['recommendations']:
                                st.markdown("**🎯 Recommendations:**")
                                for rec in analysis['recommendations']:
                                    st.markdown(f"• {rec}")
                            
                            # Follow-up questions
                            if 'follow_up_questions' in analysis and analysis['follow_up_questions']:
                                st.markdown("**❓ Suggested Follow-up Questions:**")
                                for question in analysis['follow_up_questions']:
                                    st.markdown(f"• {question}")
                            
                            # Visualization suggestions
                            if 'visualization_suggestions' in analysis and analysis['visualization_suggestions']:
                                viz_suggestions = analysis['visualization_suggestions']
                                st.markdown("**📈 Visualization Suggestions:**")
                                if isinstance(viz_suggestions, dict):
                                    st.markdown(f"• **Chart Type:** {viz_suggestions.get('type', 'N/A')}")
                                    if 'parameters' in viz_suggestions:
                                        params = viz_suggestions['parameters']
                                        st.markdown(f"• **Title:** {params.get('title', 'N/A')}")
                                        st.markdown(f"• **X-Axis:** {params.get('x_axis', 'N/A')}")
                                        st.markdown(f"• **Y-Axis:** {params.get('y_axis', 'N/A')}")
                        else:
                            # Handle string analysis
                            st.markdown(f"**🤖 AI Analysis:**\n\n{analysis}")
                    
                    # Show data
                    data = result.get("data", [])
                    if data:
                        st.subheader("📊 Results")
                        
                        # Create DataFrame for display
                        df = pd.DataFrame(data)
                        
                        # Display key columns with enhanced metrics
                        display_cols = ['player_name', 'team_name', 'league_name', 'goals', 'assists', 'age', 'position']
                        enhanced_cols = ['goals_per_90', 'assists_per_90', 'goal_contributions_per_90', 'performance_rating']
                        
                        # Add enhanced columns if available
                        available_enhanced = [col for col in enhanced_cols if col in df.columns]
                        if available_enhanced:
                            display_cols.extend(available_enhanced)
                        
                        available_cols = [col for col in display_cols if col in df.columns]
                        
                        if available_cols:
                            st.dataframe(df[available_cols], use_container_width=True)
                        
                        # Show analysis insights
                        analysis = result.get("analysis", {})
                        if analysis:
                            st.subheader("🔍 Analysis Insights")
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                if "top_scorer" in analysis:
                                    st.metric("Top Scorer", f"{analysis['top_scorer'].get('player_name', 'Unknown')} ({analysis['top_scorer'].get('goals', 0)} goals)")
                            
                            with col2:
                                if "top_assist_provider" in analysis:
                                    st.metric("Top Assist Provider", f"{analysis['top_assist_provider'].get('player_name', 'Unknown')} ({analysis['top_assist_provider'].get('assists', 0)} assists)")
                            
                            with col3:
                                if "average_goals" in analysis:
                                    st.metric("Average Goals", f"{analysis['average_goals']:.1f}")
                        
                        # Show visualization if available
                        if result.get("visualization"):
                            st.subheader("📈 Advanced Visualization")
                            viz = result.get("visualization")
                            if hasattr(viz, 'to_html'):
                                st.components.v1.html(viz.to_html(), height=600)
                            else:
                                st.plotly_chart(viz, use_container_width=True)
                        
                        # Show AI insights if available
                        ai_insights = result.get("ai_insights", "")
                        if ai_insights:
                            st.subheader("🧠 AI Insights")
                            st.markdown(ai_insights)
                    
                    # Show follow-up suggestions
                    if result.get("response_type") == "player_list":
                        st.subheader("💡 Follow-up Questions")
                        suggestions = [
                            "Create a comparison chart",
                            "Show me their detailed statistics", 
                            "Compare with players from other leagues"
                        ]
                        for suggestion in suggestions:
                            if st.button(f"💬 {suggestion}", key=f"suggestion_{suggestion}"):
                                st.session_state.query_input = suggestion
                
                else:
                    st.error(f"❌ Error: {result.get('error', 'Unknown error')}")
        else:
            st.warning("Please enter a query!")
    
    # Query history
    if 'query_history' not in st.session_state:
        st.session_state.query_history = []
    
    if st.session_state.query_history:
        st.subheader("📝 Recent Queries")
        for i, hist_query in enumerate(st.session_state.query_history[-5:]):
            if st.button(f"🔄 {hist_query}", key=f"history_{i}"):
                st.session_state.query_input = hist_query

def advanced_visualizations_page():
    """Advanced visualizations page with cutting-edge charts."""
    st.header("🎨 Advanced Visualizations")
    st.markdown("Explore cutting-edge data visualization techniques for football analytics!")
    
    # Initialize advanced visualizer
    if 'advanced_visualizer' not in st.session_state:
        st.session_state.advanced_visualizer = AdvancedFootballVisualizer()
    
    # Get data
    if st.session_state.data is None:
        st.warning("⚠️ Please load data first from the Data Loading section.")
        return
    
    # Ensure data is in the correct format
    if not isinstance(st.session_state.data, list):
        st.error("❌ Data format error. Please reload data from the Data Loading section.")
        return
    
    # Visualization type selection
    viz_type = st.selectbox(
        "Choose Visualization Type",
        [
            "Radar Chart - Player Comparison",
            "Heatmap - Performance Analysis", 
            "Network Graph - Player Connections",
            "Scatter Plot - Multi-dimensional Analysis",
            "Formation Heatmap - Team Tactics",
            "Comparison Matrix - Player Similarity",
            "Timeline - Performance Trends",
            "Advanced Bar Chart - Statistical Analysis",
            "Pie Chart - Distribution Analysis"
        ]
    )
    
    # Get player data
    players = st.session_state.data
    if not isinstance(players, list):
        st.error("❌ Data format error. Please reload data from the Data Loading section.")
        return
    
    if viz_type == "Radar Chart - Player Comparison":
        st.subheader("📊 Advanced Radar Chart")
        
        # Player selection
        selected_players = st.multiselect(
            "Select Players to Compare",
            options=[f"{p.get('player_name', 'Unknown')} ({p.get('team_name', 'Unknown')})" for p in players],
            default=[f"{p.get('player_name', 'Unknown')} ({p.get('team_name', 'Unknown')})" for p in players[:3]]
        )
        
        # Metric selection - get available numeric columns
        df = pd.DataFrame(players)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = ['_'.join(col).strip() for col in df.columns.values]
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        common_metrics = [col for col in numeric_cols if any(metric in col.lower() for metric in ['goals', 'assists', 'age', 'minutes', 'shots', 'tackles', 'passes'])]
        
        if not common_metrics:
            common_metrics = numeric_cols[:5] if numeric_cols else ['goals', 'assists']
        
        selected_metrics = st.multiselect(
            "Select Metrics",
            options=common_metrics,
            default=common_metrics[:4] if len(common_metrics) >= 4 else common_metrics
        )
        
        if selected_players and selected_metrics:
            # Filter selected players
            selected_player_data = []
            for player in players:
                player_label = f"{player.get('player_name', 'Unknown')} ({player.get('team_name', 'Unknown')})"
                if player_label in selected_players:
                    selected_player_data.append(player)
            
            if selected_player_data:
                chart = st.session_state.advanced_visualizer.create_advanced_radar_chart(
                    selected_player_data, selected_metrics, "Player Comparison Radar"
                )
                st.plotly_chart(chart, use_container_width=True)
    
    elif viz_type == "Heatmap - Performance Analysis":
        st.subheader("🔥 Performance Heatmap")
        
        # Create DataFrame from players data
        df = pd.DataFrame(players[:20])  # Use first 20 players
        
        # Flatten multi-level columns if they exist
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = ['_'.join(col).strip() for col in df.columns.values]
        
        # Get available columns for selection
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Filter to common football metrics
        common_numeric = [col for col in numeric_cols if any(metric in col.lower() for metric in ['goals', 'assists', 'age', 'minutes', 'shots', 'tackles'])]
        common_categorical = [col for col in categorical_cols if any(metric in col.lower() for metric in ['team', 'league', 'position', 'name'])]
        
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("X-axis", options=common_numeric if common_numeric else numeric_cols[:5], index=0)
        with col2:
            y_col = st.selectbox("Y-axis", options=common_categorical if common_categorical else categorical_cols[:5], index=0)
        
        value_col = st.selectbox("Value", options=common_numeric if common_numeric else numeric_cols[:5], index=0)
        
        if x_col and y_col and value_col:
            chart = st.session_state.advanced_visualizer.create_heatmap_visualization(
                df, x_col, y_col, value_col, "Performance Heatmap"
            )
            st.plotly_chart(chart, use_container_width=True)
        else:
            st.warning("Please select valid columns for the heatmap")
    
    elif viz_type == "Network Graph - Player Connections":
        st.subheader("🕸️ Player Network Graph")
        
        # Limit to first 10 players for performance
        network_players = players[:10]
        
        # Generate connections
        connections = st.session_state.advanced_visualizer._generate_player_connections(network_players)
        
        if connections:
            chart = st.session_state.advanced_visualizer.create_network_visualization(
                network_players, connections, "Player Network"
            )
            st.plotly_chart(chart, use_container_width=True)
        else:
            st.warning("No connections found for network visualization")
    
    elif viz_type == "Scatter Plot - Multi-dimensional Analysis":
        st.subheader("📈 Multi-dimensional Scatter Plot")
        
        df = pd.DataFrame(players)
        
        # Flatten multi-level columns if they exist
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = ['_'.join(col).strip() for col in df.columns.values]
        
        # Get available numeric columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        common_numeric = [col for col in numeric_cols if any(metric in col.lower() for metric in ['goals', 'assists', 'age', 'minutes', 'shots', 'tackles'])]
        
        if not common_numeric:
            st.warning("No numeric columns available for scatter plot")
            return
        
        col1, col2, col3 = st.columns(3)
        with col1:
            x_col = st.selectbox("X-axis", options=common_numeric, index=0)
        with col2:
            y_col = st.selectbox("Y-axis", options=common_numeric, index=min(1, len(common_numeric)-1))
        with col3:
            size_options = [None] + common_numeric
            size_col = st.selectbox("Size", options=size_options, index=0)
        
        chart = st.session_state.advanced_visualizer.create_advanced_scatter_plot(
            df, x_col, y_col, size_col, color_col=None, title="Multi-dimensional Analysis"
        )
        st.plotly_chart(chart, use_container_width=True)
    
    elif viz_type == "Formation Heatmap - Team Tactics":
        st.subheader("⚽ Team Formation Heatmap")
        
        # Get unique teams
        teams = list(set([p.get('team_name', 'Unknown') for p in players if p.get('team_name') and p.get('team_name') != 'Unknown']))
        
        if not teams:
            st.warning("No teams found in the data")
            return
        
        team = st.selectbox(
            "Select Team",
            options=teams,
            index=0
        )
        
        formation = st.selectbox(
            "Formation",
            options=["4-3-3", "4-4-2", "3-5-2", "4-2-3-1"],
            index=0
        )
        
        team_players = [p for p in players if p.get('team_name') == team]
        
        if team_players:
            chart = st.session_state.advanced_visualizer.create_team_formation_heatmap(
                {"players": team_players}, formation, f"{team} Formation"
            )
            st.plotly_chart(chart, use_container_width=True)
        else:
            st.warning(f"No players found for team: {team}")
    
    elif viz_type == "Comparison Matrix - Player Similarity":
        st.subheader("🔍 Player Similarity Matrix")
        
        # Get available metrics
        df = pd.DataFrame(players)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = ['_'.join(col).strip() for col in df.columns.values]
        
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        common_metrics = [col for col in numeric_cols if any(metric in col.lower() for metric in ['goals', 'assists', 'age', 'minutes', 'shots', 'tackles'])]
        
        if not common_metrics:
            common_metrics = numeric_cols[:5] if numeric_cols else ['goals', 'assists']
        
        # Select players for comparison
        selected_players = st.multiselect(
            "Select Players for Comparison",
            options=[f"{p.get('player_name', 'Unknown')} ({p.get('team_name', 'Unknown')})" for p in players],
            default=[f"{p.get('player_name', 'Unknown')} ({p.get('team_name', 'Unknown')})" for p in players[:5]]
        )
        
        # Select metrics
        metrics = st.multiselect(
            "Select Metrics for Similarity",
            options=common_metrics,
            default=common_metrics[:2] if len(common_metrics) >= 2 else common_metrics
        )
        
        if selected_players and metrics:
            # Filter selected players
            selected_player_data = []
            for player in players:
                player_label = f"{player.get('player_name', 'Unknown')} ({player.get('team_name', 'Unknown')})"
                if player_label in selected_players:
                    selected_player_data.append(player)
            
            if selected_player_data:
                chart = st.session_state.advanced_visualizer.create_metric_comparison_matrix(
                    selected_player_data, metrics, "Player Similarity Matrix"
                )
                st.plotly_chart(chart, use_container_width=True)
            else:
                st.warning("No players selected for comparison")
        else:
            st.warning("Please select both players and metrics for comparison")
    
    elif viz_type == "Advanced Bar Chart - Statistical Analysis":
        st.subheader("📊 Advanced Bar Chart")
        
        df = pd.DataFrame(players)
        
        # Flatten multi-level columns if they exist
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = ['_'.join(col).strip() for col in df.columns.values]
        
        # Get available columns
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        
        # Filter to common football metrics
        common_numeric = [col for col in numeric_cols if any(metric in col.lower() for metric in ['goals', 'assists', 'age', 'minutes', 'shots', 'tackles'])]
        common_categorical = [col for col in categorical_cols if any(metric in col.lower() for metric in ['team', 'league', 'position', 'name'])]
        
        if not common_numeric or not common_categorical:
            st.warning("Insufficient data for bar chart")
            return
        
        col1, col2 = st.columns(2)
        with col1:
            x_col = st.selectbox("X-axis", options=common_categorical, index=0)
        with col2:
            y_col = st.selectbox("Y-axis", options=common_numeric, index=0)
        
        color_options = [None] + common_categorical
        color_col = st.selectbox("Color by", options=color_options, index=0)
        
        if x_col and y_col:
            chart = st.session_state.advanced_visualizer.create_advanced_bar_chart(
                df, x_col, y_col, color_col, "Statistical Analysis"
            )
            st.plotly_chart(chart, use_container_width=True)
        else:
            st.warning("Please select valid columns for the bar chart")
    
    elif viz_type == "Timeline - Performance Trends":
        st.subheader("📈 Performance Timeline")
        
        # Select a player for timeline
        player_options = [f"{p.get('player_name', 'Unknown')} ({p.get('team_name', 'Unknown')})" for p in players]
        selected_player = st.selectbox("Select Player", options=player_options, index=0)
        
        if selected_player:
            # Find the selected player
            selected_player_data = None
            for player in players:
                player_label = f"{player.get('player_name', 'Unknown')} ({player.get('team_name', 'Unknown')})"
                if player_label == selected_player:
                    selected_player_data = player
                    break
            
            if selected_player_data:
                # Get available metrics
                df = pd.DataFrame([selected_player_data])
                if isinstance(df.columns, pd.MultiIndex):
                    df.columns = ['_'.join(col).strip() for col in df.columns.values]
                
                numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                common_metrics = [col for col in numeric_cols if any(metric in col.lower() for metric in ['goals', 'assists', 'age', 'minutes', 'shots', 'tackles'])]
                
                if common_metrics:
                    metric = st.selectbox("Select Metric", options=common_metrics, index=0)
                    
                    # Create timeline data (simulated for demo)
                    timeline_data = []
                    for i in range(10):  # 10 matches
                        match_data = selected_player_data.copy()
                        match_data['match_number'] = i + 1
                        # Simulate some variation in performance
                        if metric in match_data:
                            base_value = match_data[metric]
                            if isinstance(base_value, (int, float)):
                                match_data[metric] = max(0, base_value + np.random.normal(0, base_value * 0.1))
                        timeline_data.append(match_data)
                    
                    chart = st.session_state.advanced_visualizer.create_performance_timeline(
                        timeline_data, metric, f"{selected_player} Performance Timeline"
                    )
                    st.plotly_chart(chart, use_container_width=True)
                else:
                    st.warning("No numeric metrics available for timeline")
            else:
                st.warning("Player not found")
    
    elif viz_type == "Pie Chart - Distribution Analysis":
        st.subheader("🥧 Distribution Analysis")
        
        df = pd.DataFrame(players)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = ['_'.join(col).strip() for col in df.columns.values]
        
        # Get categorical columns for pie chart
        categorical_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
        common_categorical = [col for col in categorical_cols if any(metric in col.lower() for metric in ['team', 'league', 'position', 'name'])]
        
        if common_categorical:
            category_col = st.selectbox("Select Category", options=common_categorical, index=0)
            
            # Get value column
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            common_numeric = [col for col in numeric_cols if any(metric in col.lower() for metric in ['goals', 'assists', 'age', 'minutes', 'shots', 'tackles'])]
            
            if common_numeric:
                value_col = st.selectbox("Select Value", options=common_numeric, index=0)
                
                # Create pie chart data
                pie_data = df.groupby(category_col)[value_col].sum().reset_index()
                
                chart = st.session_state.advanced_visualizer.create_advanced_pie_chart(
                    pie_data, value_col, category_col, f"{category_col} Distribution"
                )
                st.plotly_chart(chart, use_container_width=True)
            else:
                st.warning("No numeric columns available for pie chart")
        else:
            st.warning("No categorical columns available for pie chart")
    
    # Add insights section
    st.markdown("---")
    st.subheader("💡 Visualization Insights")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Players", len(players))
    with col2:
        st.metric("Teams Represented", len(set([p.get('team_name', '') for p in players if p.get('team_name')])))
    with col3:
        st.metric("Leagues Covered", len(set([p.get('league_name', '') for p in players if p.get('league_name')])))

def player_comparison_page():
    """Player comparison analysis page."""
    st.header("📊 Player Comparison")
    
    # Check if data is loaded
    if 'data' not in st.session_state or st.session_state.data is None:
        st.warning("⚠️ Please load data first from the Data Loading section.")
        return
    
    # Player selection
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Get player names from the data
        df = get_dataframe()
        if df is not None and 'player_name' in df.columns:
            available_players = df['player_name'].tolist()
        elif isinstance(st.session_state.data, list):
            available_players = [p.get('player_name', 'Unknown') for p in st.session_state.data if isinstance(p, dict)]
        else:
            available_players = []
            st.error("No player names found in data")
        
        selected_players = st.multiselect(
            "Select Players to Compare",
            available_players,
            default=available_players[:4] if len(available_players) >= 4 else available_players,
            help="Select up to 5 players for comparison"
        )
    
    with col2:
        max_players = st.slider("Max Players", 2, 5, 4)
        if len(selected_players) > max_players:
            selected_players = selected_players[:max_players]
            st.warning(f"Limited to {max_players} players")
    
    if not selected_players:
        st.warning("Please select at least one player to compare.")
        return
    
    # Metric selection
    st.subheader("📈 Select Metrics")
    
    # Group metrics by category
    metric_categories = {
        "Shooting": ["goals", "assists", "shots", "shots_on_target", "xG", "goals_per_shot"],
        "Passing": ["passes_completed", "pass_accuracy", "progressive_passes", "key_passes"],
        "Defending": ["tackles", "interceptions", "duels_won", "aerial_duels_won"],
        "Dribbling": ["dribbles_attempted", "dribbles_completed", "dribble_success_rate"]
    }
    
    selected_metrics = []
    for category, metrics in metric_categories.items():
        with st.expander(f"{category} Metrics"):
            category_metrics = st.multiselect(
                f"Select {category} metrics",
                metrics,
                default=metrics[:2] if len(metrics) >= 2 else metrics,
                key=f"metrics_{category}"
            )
            selected_metrics.extend(category_metrics)
    
    if not selected_metrics:
        st.warning("Please select at least one metric to compare.")
        return
    
    # Visualization type selection
    viz_type = st.selectbox(
        "Choose Visualization Type",
        ["Radar Chart", "Bar Chart", "Scatter Plot", "Data Table"]
    )
    
    # Generate visualization
    if st.button("Generate Comparison", type="primary"):
        with st.spinner("Generating comparison..."):
            try:
                # Check if visualizer is initialized
                if st.session_state.visualizer is None:
                    st.error("❌ Please load data first before generating visualizations.")
                    return
                
                if viz_type == "Radar Chart":
                    fig = st.session_state.visualizer.create_radar_chart(
                        selected_players,
                        selected_metrics,
                        f"Player Comparison - {viz_type}"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                elif viz_type == "Bar Chart":
                    # Create multiple bar charts for different metrics
                    for metric in selected_metrics[:4]:  # Limit to 4 metrics for readability
                        fig = st.session_state.visualizer.create_bar_chart(
                            selected_players,
                            metric,
                            f"{metric.replace('_', ' ').title()} Comparison"
                        )
                        st.plotly_chart(fig, use_container_width=True)
                
                elif viz_type == "Scatter Plot":
                    if len(selected_metrics) >= 2:
                        fig = st.session_state.visualizer.create_scatter_plot(
                            selected_metrics[0],
                            selected_metrics[1],
                            selected_metrics[2] if len(selected_metrics) > 2 else None,
                            f"{selected_metrics[0].replace('_', ' ').title()} vs {selected_metrics[1].replace('_', ' ').title()}"
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.warning("Scatter plot requires at least 2 metrics.")
                
                elif viz_type == "Data Table":
                    fig = st.session_state.visualizer.create_data_table(
                        selected_players,
                        selected_metrics,
                        "Player Statistics Comparison"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
            except Exception as e:
                st.error(f"Error generating visualization: {str(e)}")

def battle_royale_page():
    """Battle Royale themed competitions page."""
    st.header("🏆 Battle Royale")
    
    # Check if data is loaded
    if 'data' not in st.session_state or st.session_state.data is None:
        st.warning("⚠️ Please load data first from the Data Loading section.")
        return
    
    # Theme selection
    available_themes = list(st.session_state.battle_royale.themes.keys())
    selected_theme = st.selectbox(
        "Choose Battle Royale Theme",
        available_themes,
        help="Select a themed competition to see which players excel"
    )
    
    if selected_theme:
        theme_info = st.session_state.battle_royale.themes[selected_theme]
        st.info(f"**{selected_theme}**: {theme_info['description']}")
        
        # Number of players
        num_players = st.slider("Number of Players", 4, 12, 8)
        
        # Generate Battle Royale
        if st.button("Generate Battle Royale", type="primary"):
            with st.spinner("Creating Battle Royale..."):
                try:
                    battle_royale = st.session_state.battle_royale.create_battle_royale(
                        selected_theme, 
                        top_n=num_players
                    )
                    
                    # Display results
                    st.subheader(f"🏆 {selected_theme} - Results")
                    
                    # Create two columns for visualizations
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Top 4 radar chart
                        if st.session_state.visualizer is not None:
                            top_4 = sorted(battle_royale['players'], 
                                         key=lambda x: battle_royale['scores'][x], 
                                         reverse=True)[:4]
                            
                            radar_fig = st.session_state.visualizer.create_radar_chart(
                                top_4,
                                theme_info['metrics'],
                                f"{selected_theme} - Top 4 Players"
                            )
                            st.plotly_chart(radar_fig, use_container_width=True)
                        else:
                            st.warning("Visualizer not initialized. Please load data first.")
                    
                    with col2:
                        # All players bar chart
                        if st.session_state.visualizer is not None:
                            bar_fig = st.session_state.visualizer.create_bar_chart(
                                battle_royale['players'],
                                "goals",  # This would be theme score in real implementation
                                f"{selected_theme} - All Players"
                            )
                            st.plotly_chart(bar_fig, use_container_width=True)
                        else:
                            st.warning("Visualizer not initialized. Please load data first.")
                    
                    # Display ranking table
                    st.subheader("📊 Ranking")
                    ranking_data = []
                    for player in sorted(battle_royale['players'], 
                                       key=lambda x: battle_royale['scores'][x], 
                                       reverse=True):
                        ranking_data.append({
                            "Rank": len(ranking_data) + 1,
                            "Player": player,
                            "Score": battle_royale['scores'][player]
                        })
                    
                    ranking_df = pd.DataFrame(ranking_data)
                    st.dataframe(ranking_df, use_container_width=True)
                    
                except Exception as e:
                    st.error(f"Error creating Battle Royale: {str(e)}")

def custom_metrics_page():
    """Custom metrics creation and analysis page."""
    st.header("📈 Custom Metrics")
    
    # Display existing metrics
    st.subheader("Existing Custom Metrics")
    
    if st.session_state.metrics_engine.metrics:
        for name, info in st.session_state.metrics_engine.metrics.items():
            with st.expander(f"📊 {name}"):
                st.write(f"**Description:** {info['description']}")
                st.write("**Formula:**")
                for metric, weight in info['formula'].items():
                    st.write(f"- {metric}: {weight}")
    
    # Create new metric
    st.subheader("Create New Custom Metric")
    
    with st.form("new_metric_form"):
        metric_name = st.text_input("Metric Name", placeholder="e.g., Press Resistance Score")
        metric_description = st.text_area("Description", placeholder="Describe what this metric measures")
        
        st.write("**Select metrics and weights:**")
        
        # Get available metrics
        df = get_dataframe()
        available_metrics = [col for col in df.columns 
                           if col not in ['player_name', 'position', 'league', 'age']]
        
        metric_weights = {}
        for metric in available_metrics:
            weight = st.slider(f"{metric}", 0.0, 1.0, 0.0, 0.1, key=f"weight_{metric}")
            if weight > 0:
                metric_weights[metric] = weight
        
        submitted = st.form_submit_button("Create Metric", type="primary")
        
        if submitted:
            if metric_name and metric_description and metric_weights:
                try:
                    st.session_state.metrics_engine.create_metric(
                        metric_name,
                        metric_weights,
                        metric_description
                    )
                    st.success(f"Metric '{metric_name}' created successfully!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Error creating metric: {str(e)}")
            else:
                st.warning("Please fill in all fields and select at least one metric with weight > 0.")
    
    # Analyze with custom metrics
    if st.session_state.metrics_engine.metrics:
        st.subheader("Analyze with Custom Metrics")
        
        selected_metric = st.selectbox(
            "Select Custom Metric",
            list(st.session_state.metrics_engine.metrics.keys())
        )
        
        if st.button("Calculate Rankings", type="primary"):
            with st.spinner("Calculating rankings..."):
                try:
                    ranking = st.session_state.metrics_engine.rank_players(selected_metric)
                    
                    # Display top 10
                    st.subheader(f"Top 10 - {selected_metric}")
                    top_10 = ranking.head(10)[['player_name', 'position', 'league', f'{selected_metric}_score']]
                    st.dataframe(top_10, use_container_width=True)
                    
                    # Create visualization
                    fig = st.session_state.visualizer.create_bar_chart(
                        ranking.head(10)['player_name'].tolist(),
                        f"{selected_metric}_score",
                        f"Top 10 - {selected_metric}"
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                except Exception as e:
                    st.error(f"Error calculating rankings: {str(e)}")

def data_explorer_page():
    """Data exploration and analysis page."""
    st.header("🔍 Data Explorer")
    
    # Data overview
    st.subheader("Data Overview")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Players", len(st.session_state.data))
    
    with col2:
        df = get_dataframe()
        if df is not None and 'league_name' in df.columns:
            st.metric("Leagues", df['league_name'].nunique())
        else:
            st.metric("Leagues", "N/A")
    
    with col3:
        df = get_dataframe()
        if df is not None and 'position' in df.columns:
            st.metric("Positions", df['position'].nunique())
        else:
            st.metric("Positions", "N/A")
    
    with col4:
        df = get_dataframe()
        if df is not None and 'age' in df.columns:
            st.metric("Average Age", round(df['age'].mean(), 1))
        else:
            st.metric("Average Age", "N/A")
    
    # Filters
    st.subheader("Filters")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        df = get_dataframe()
        if df is not None and 'league_name' in df.columns:
            selected_leagues = st.multiselect(
                "Filter by League",
                df['league_name'].unique(),
                default=df['league_name'].unique()
            )
        else:
            selected_leagues = []
            st.info("No league data available")
    
    with col2:
        df = get_dataframe()
        if df is not None and 'position' in df.columns:
            selected_positions = st.multiselect(
                "Filter by Position",
                df['position'].unique(),
                default=df['position'].unique()
            )
        else:
            selected_positions = []
            st.info("No position data available")
    
    with col3:
        df = get_dataframe()
        if df is not None and 'age' in df.columns:
            age_range = st.slider(
                "Age Range",
                int(df['age'].min()),
                int(df['age'].max()),
                (int(df['age'].min()), int(df['age'].max()))
            )
        else:
            age_range = (0, 100)
            st.info("No age data available")
    
    # Apply filters
    filtered_data = st.session_state.data.copy()
    
    df = get_dataframe()
    if 'league_name' in df.columns and selected_leagues:
        filtered_data = filtered_data[filtered_data['league_name'].isin(selected_leagues)]
    
    if 'position' in df.columns and selected_positions:
        filtered_data = filtered_data[filtered_data['position'].isin(selected_positions)]
    
    if 'age' in df.columns:
        filtered_data = filtered_data[
            (filtered_data['age'] >= age_range[0]) &
            (filtered_data['age'] <= age_range[1])
        ]
    
    st.write(f"**Filtered Results:** {len(filtered_data)} players")
    
    # Display filtered data
    if len(filtered_data) > 0:
        st.subheader("Filtered Data")
        
        # Select columns to display
        available_columns = df.columns.tolist()
        default_columns = []
        
        # Set default columns based on what's available
        for col in ['player_name', 'position', 'league_name', 'age', 'goals', 'assists']:
            if col in available_columns:
                default_columns.append(col)
        
        display_columns = st.multiselect(
            "Select columns to display",
            available_columns,
            default=default_columns
        )
        
        if display_columns:
            st.dataframe(filtered_data[display_columns], use_container_width=True)
        
        # Quick analysis
        st.subheader("Quick Analysis")
        
        if st.button("Generate Analysis", type="primary"):
            with st.spinner("Analyzing data..."):
                try:
                    # Top scorers
                    if 'goals' in df.columns:
                        st.write("**Top 5 Goalscorers:**")
                        scorer_cols = ['player_name', 'goals']
                        if 'league_name' in df.columns:
                            scorer_cols.append('league_name')
                        top_scorers = filtered_data.nlargest(5, 'goals')[scorer_cols]
                        st.dataframe(top_scorers, use_container_width=True)
                    
                    # Top assist makers
                    if 'assists' in df.columns:
                        st.write("**Top 5 Assist Makers:**")
                        assist_cols = ['player_name', 'assists']
                        if 'league_name' in df.columns:
                            assist_cols.append('league_name')
                        top_assists = filtered_data.nlargest(5, 'assists')[assist_cols]
                        st.dataframe(top_assists, use_container_width=True)
                    
                    # Position analysis
                    if 'position' in df.columns and 'goals' in df.columns:
                        st.write("**Goals by Position:**")
                        position_goals = filtered_data.groupby('position')['goals'].mean().sort_values(ascending=False)
                        st.bar_chart(position_goals)
                    
                except Exception as e:
                    st.error(f"Error in analysis: {str(e)}")
    else:
        st.warning("No players match the selected filters.")

if __name__ == "__main__":
    main()
