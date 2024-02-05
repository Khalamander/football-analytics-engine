"""
Overhauled Streamlit App - Self-Sufficient Football Analytics Engine
No manual data loading required - AI handles everything autonomously.
"""
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from typing import Dict, List, Any
import logging

# Import the new self-sufficient AI engine
from ai.self_sufficient_ai_engine import self_sufficient_ai

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="Football Analytics Engine - Self-Sufficient AI",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    """Main application function."""
    st.title("⚽ Football Analytics Engine - Self-Sufficient AI")
    st.markdown("---")
    
    # Sidebar
    with st.sidebar:
        st.header("🎯 Navigation")
        page = st.selectbox(
            "Choose a page:",
            ["🤖 AI Query", "📊 Data Quality", "🔧 System Status"]
        )
        
        st.markdown("---")
        
        # System status
        st.header("🔧 System Status")
        if self_sufficient_ai.enabled:
            st.success("✅ AI Engine: Active")
        else:
            st.error("❌ AI Engine: Disabled (No API Key)")
        
        # Data quality indicator
        try:
            quality_report = self_sufficient_ai.get_data_quality_report()
            quality_score = quality_report.get('data_quality_score', 0)
            
            if quality_score > 80:
                st.success(f"✅ Data Quality: {quality_score:.1f}%")
            elif quality_score > 50:
                st.warning(f"⚠️ Data Quality: {quality_score:.1f}%")
            else:
                st.error(f"❌ Data Quality: {quality_score:.1f}%")
        except:
            st.warning("⚠️ Data Quality: Unknown")
    
    # Route to appropriate page
    if page == "🤖 AI Query":
        ai_query_page()
    elif page == "📊 Data Quality":
        data_quality_page()
    elif page == "🔧 System Status":
        system_status_page()

def ai_query_page():
    """AI Query page with self-sufficient functionality."""
    st.header("🤖 AI Query - Self-Sufficient Analysis")
    
    st.markdown("""
    **🎯 How it works:**
    1. Ask any football-related question in natural language
    2. AI automatically fetches relevant data from the database
    3. AI analyzes the data and provides insights
    4. AI creates appropriate visualizations automatically
    5. No manual data loading required!
    """)
    
    # Example queries
    with st.expander("💡 Example Queries"):
        st.markdown("""
        **Player Analysis:**
        - "Who are the best midfielders under 25 in the Premier League?"
        - "Find players with the best xG to goals ratio"
        - "Show me young forwards under 23 in La Liga"
        
        **Comparisons:**
        - "Compare the best and second best playmakers in the Premier League"
        - "Who are the top 5 goal scorers in Serie A?"
        
        **Advanced Metrics:**
        - "Find defenders over 30 with the most tackles in the Bundesliga"
        - "Show me players with the highest pass completion rate"
        """)
    
    # Query input
    query = st.text_area(
        "Ask your question:",
        placeholder="e.g., Who are the best midfielders under 25 in the Premier League?",
        height=100
    )
    
    # Process query button
    if st.button("🚀 Analyze Query", type="primary"):
        if query.strip():
            with st.spinner("🤖 AI is analyzing your query..."):
                # Process the query using self-sufficient AI
                result = self_sufficient_ai.process_query(query)
                
                if result.get("success"):
                    st.success("✅ Query processed successfully!")
                    
                    # Display AI analysis
                    analysis = result.get('analysis', {})
                    if isinstance(analysis, dict):
                        display_ai_analysis(analysis)
                    else:
                        st.markdown(f"**🤖 AI Analysis:**\n\n{analysis}")
                    
                    # Display data
                    data = result.get('data', [])
                    if data:
                        st.subheader("📊 Results")
                        
                        # Create DataFrame for display
                        df = pd.DataFrame(data)
                        
                        # Show data table
                        st.dataframe(df, use_container_width=True)
                        
                        # Show data summary
                        st.subheader("📈 Data Summary")
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.metric("Total Players", len(df))
                        
                        with col2:
                            if 'goals' in df.columns:
                                total_goals = df['goals'].sum()
                                st.metric("Total Goals", total_goals)
                        
                        with col3:
                            if 'assists' in df.columns:
                                total_assists = df['assists'].sum()
                                st.metric("Total Assists", total_assists)
                    
                    # Display visualization
                    visualization = result.get('visualization')
                    if visualization:
                        st.subheader("📊 Automatic Visualization")
                        st.plotly_chart(visualization, use_container_width=True)
                    
                    # Display data quality info
                    data_quality = result.get('data_quality', {})
                    if data_quality:
                        with st.expander("🔍 Data Quality Report"):
                            st.json(data_quality)
                
                else:
                    st.error(f"❌ Query failed: {result.get('error', 'Unknown error')}")
        else:
            st.warning("Please enter a query to analyze.")

def display_ai_analysis(analysis: Dict[str, Any]):
    """Display AI analysis in a formatted way."""
    st.subheader("🤖 AI Analysis")
    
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

def data_quality_page():
    """Data quality monitoring page."""
    st.header("📊 Data Quality Monitor")
    
    try:
        quality_report = self_sufficient_ai.get_data_quality_report()
        
        # Overall quality score
        quality_score = quality_report.get('data_quality_score', 0)
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Overall Quality Score", f"{quality_score:.1f}%")
        
        with col2:
            total_players = quality_report.get('total_players', 0)
            st.metric("Total Players", total_players)
        
        with col3:
            players_with_stats = quality_report.get('players_with_stats', 0)
            st.metric("Players with Stats", players_with_stats)
        
        # Detailed statistics
        st.subheader("📈 Statistics Completeness")
        
        stats_completeness = quality_report.get('stats_completeness', {})
        
        for stat, info in stats_completeness.items():
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.write(f"**{stat.upper()}**")
            
            with col2:
                percentage = info.get('percentage', 0)
                if percentage > 80:
                    st.success(f"{percentage:.1f}%")
                elif percentage > 50:
                    st.warning(f"{percentage:.1f}%")
                else:
                    st.error(f"{percentage:.1f}%")
        
        # Raw data
        with st.expander("🔍 Raw Quality Report"):
            st.json(quality_report)
    
    except Exception as e:
        st.error(f"Error loading data quality report: {e}")

def system_status_page():
    """System status and configuration page."""
    st.header("🔧 System Status")
    
    # AI Engine Status
    st.subheader("🤖 AI Engine")
    if self_sufficient_ai.enabled:
        st.success("✅ AI Engine is active and ready")
        st.info("• Gemini API: Connected")
        st.info("• NLP Processor: Active")
        st.info("• Data Manager: Active")
        st.info("• Visualization Engine: Active")
    else:
        st.error("❌ AI Engine is disabled")
        st.warning("Please set the GEMINI_API_KEY environment variable")
    
    # Data Manager Status
    st.subheader("📊 Data Manager")
    try:
        # Test data manager
        test_data = self_sufficient_ai.data_manager.get_players_with_filters(limit=1)
        if test_data:
            st.success("✅ Data Manager is working")
            st.info(f"• Database: Connected")
            st.info(f"• API: Available")
            st.info(f"• Cache: Active")
        else:
            st.warning("⚠️ Data Manager: No data available")
    except Exception as e:
        st.error(f"❌ Data Manager error: {e}")
    
    # Visualization Engine Status
    st.subheader("📈 Visualization Engine")
    try:
        available_charts = self_sufficient_ai.visualizer.get_available_chart_types()
        st.success("✅ Visualization Engine is active")
        st.info(f"• Available chart types: {len(available_charts)}")
        st.info(f"• Charts: {', '.join(available_charts)}")
    except Exception as e:
        st.error(f"❌ Visualization Engine error: {e}")
    
    # System Information
    st.subheader("ℹ️ System Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.info("**Version:** 2.0.0 (Overhauled)")
        st.info("**Architecture:** Self-Sufficient AI")
        st.info("**Data Source:** Dynamic API + Database")
    
    with col2:
        st.info("**AI Model:** Gemini 1.5 Flash")
        st.info("**Visualization:** Plotly")
        st.info("**Database:** SQLite")

if __name__ == "__main__":
    main()
