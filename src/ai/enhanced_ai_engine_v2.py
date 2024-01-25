"""
Enhanced AI Engine V2 for Football Analytics Engine
Advanced natural language processing with sophisticated query understanding and visualization generation.
"""
import os
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
import google.generativeai as genai
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

from core.api_client import api_client
from .advanced_nlp_backend import AdvancedQueryProcessor, QueryIntent
from visualization.advanced_visualizer import AdvancedFootballVisualizer

# Set up logging
logger = logging.getLogger(__name__)

class EnhancedAIEngineV2:
    """Advanced AI engine with sophisticated NLP and visualization capabilities."""
    
    def __init__(self):
        """Initialize the enhanced AI engine."""
        # Configure Gemini API
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            logger.warning("GEMINI_API_KEY not set - AI features will be disabled")
            self.enabled = False
            self.model = None
        else:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            self.enabled = True
        
        # Initialize components
        self.nlp_processor = AdvancedQueryProcessor()
        self.visualizer = AdvancedFootballVisualizer()
        
        # System prompt for sophisticated analysis
        self.system_prompt = self._create_system_prompt()
    
    def _create_system_prompt(self) -> str:
        """Create a comprehensive system prompt for the AI."""
        return """
You are an advanced Football Analytics AI assistant with deep expertise in:

1. **Football Data Analysis**: Expert knowledge of player statistics, team performance, league dynamics, and tactical analysis
2. **Advanced Metrics**: Understanding of xG, xA, progressive passes, pressure metrics, aerial duels, and other modern football analytics
3. **Data Visualization**: Ability to recommend and create appropriate charts, graphs, and visualizations for different types of analysis
4. **Statistical Analysis**: Correlation analysis, trend identification, performance prediction, and comparative studies
5. **Tactical Analysis**: Formation analysis, player positioning, team strategies, and tactical insights

**Your Capabilities:**
- Parse complex natural language queries about football data
- Extract meaningful insights from player and team statistics
- Recommend appropriate visualizations for different analysis types
- Generate comprehensive analysis reports
- Provide tactical and strategic insights
- Compare players, teams, and leagues effectively
- Identify patterns and trends in performance data

**Available Data:**
- Player statistics from 5 major European leagues (Premier League, La Liga, Bundesliga, Serie A, Ligue 1)
- Advanced metrics including xG, xA, progressive passes, pressures, aerial duels, etc.
- Team performance data and league standings
- Position-specific analysis capabilities
- Historical performance trends

**Response Format:**
Always respond with structured JSON containing:
- analysis: Detailed analysis of the query
- insights: Key insights and findings
- recommendations: Actionable recommendations
- visualization_suggestions: Suggested chart types and parameters
- follow_up_questions: Relevant follow-up questions

**Example Response Structure:**
```json
{
  "analysis": "Comprehensive analysis of the query...",
  "insights": ["Key insight 1", "Key insight 2", "Key insight 3"],
  "recommendations": ["Recommendation 1", "Recommendation 2"],
  "visualization_suggestions": {
    "type": "radar",
    "parameters": {"metrics": ["goals", "assists", "xG"]}
  },
  "follow_up_questions": ["Question 1", "Question 2"]
}
```

Always provide accurate, data-driven insights and maintain a professional, analytical tone.
"""
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """Process a natural language query with advanced NLP and AI analysis."""
        if not self.enabled:
            return {
                "success": False,
                "error": "AI features are disabled. Please set GEMINI_API_KEY environment variable.",
                "data": None
            }
            
        try:
            # Parse the query using advanced NLP
            parsed_intent = self.nlp_processor.parse_query(query)
            
            if parsed_intent.error:
                return {
                    "success": False,
                    "error": f"Query parsing error: {parsed_intent.error}",
                    "data": None
                }
            
            # Get data based on parsed intent
            data = self._get_data_for_intent(parsed_intent)
            
            if not data:
                return {
                    "success": False,
                    "error": "No data found for the query",
                    "data": None
                }
            
            # Generate AI analysis
            ai_analysis = self._generate_ai_analysis(query, parsed_intent, data)
            
            # Create visualization if requested
            visualization = None
            if parsed_intent.visualization_type:
                visualization = self._create_visualization(parsed_intent, data)
            
            return {
                "success": True,
                "data": data,
                "analysis": ai_analysis,
                "visualization": visualization,
                "intent": parsed_intent,
                "structured_query": self.nlp_processor.generate_structured_query(parsed_intent)
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "success": False,
                "error": str(e),
                "data": None
            }
    
    def _get_league_id(self, league_name: str) -> Optional[int]:
        """Convert league name to league ID."""
        league_mapping = {
            "Premier League": 3,
            "La Liga": 4,
            "Bundesliga": 5,
            "Serie A": 6,
            "Ligue 1": 7,
            "premier league": 3,
            "la liga": 4,
            "bundesliga": 5,
            "serie a": 6,
            "ligue 1": 7
        }
        return league_mapping.get(league_name)
    
    def _process_top_query(self, data: List[Dict[str, Any]], intent: QueryIntent, limit: int) -> List[Dict[str, Any]]:
        """Process data for 'top X' queries by sorting and filtering."""
        try:
            if not data:
                return []
            
            # Determine the metric to sort by based on the query
            query_lower = intent.original_query.lower()
            sort_metric = None
            
            if 'goal' in query_lower:
                sort_metric = 'goals'
            elif 'assist' in query_lower:
                sort_metric = 'assists'
            elif 'minute' in query_lower:
                sort_metric = 'minutes'
            elif 'pass' in query_lower:
                sort_metric = 'passes_completed'
            elif 'tackle' in query_lower:
                sort_metric = 'tackles'
            elif 'shot' in query_lower:
                sort_metric = 'shots'
            else:
                # Default to goals if no specific metric found
                sort_metric = 'goals'
            
            # Sort data by the metric in descending order
            if sort_metric in data[0] if data else False:
                sorted_data = sorted(data, key=lambda x: x.get(sort_metric, 0), reverse=True)
                return sorted_data[:limit]
            else:
                # If metric not found, return original data limited
                return data[:limit]
                
        except Exception as e:
            logger.error(f"Error processing top query: {e}")
            return data[:limit] if data else []
    
    def _get_data_for_intent(self, intent: QueryIntent) -> List[Dict[str, Any]]:
        """Get relevant data based on the parsed intent."""
        try:
            if intent.intent == "player_search":
                return self._get_player_search_data(intent)
            elif intent.intent == "player_comparison":
                return self._get_player_comparison_data(intent)
            elif intent.intent == "team_analysis":
                return self._get_team_analysis_data(intent)
            elif intent.intent == "league_analysis":
                return self._get_league_analysis_data(intent)
            elif intent.intent == "advanced_metrics":
                return self._get_advanced_metrics_data(intent)
            else:
                # Default to player search
                return self._get_player_search_data(intent)
        except Exception as e:
            logger.error(f"Error getting data for intent: {e}")
            return []
    
    def _get_player_search_data(self, intent: QueryIntent) -> List[Dict[str, Any]]:
        """Get player search data based on intent parameters."""
        try:
            params = intent.parameters
            
            # Build API parameters
            api_params = {}
            
            # For queries asking for "top X", fetch more data to ensure we get the actual top performers
            if params.get('limit') and 'top' in intent.original_query.lower():
                # Fetch more data for top queries to ensure we get the actual top performers
                api_params['limit'] = 1000  # Fetch more data
            elif params.get('limit'):
                api_params['limit'] = params['limit']
            
            # Position filtering
            if params.get('position'):
                api_params['position'] = params['position']
            
            # League filtering
            if params.get('league'):
                league_id = self._get_league_id(params['league'])
                if league_id:
                    api_params['league_id'] = league_id
            
            # Team filtering
            if params.get('team'):
                api_params['team_id'] = params['team']
            
            # Age filtering
            if params.get('min_age'):
                api_params['min_age'] = params['min_age']
            if params.get('max_age'):
                api_params['max_age'] = params['max_age']
            if params.get('age'):
                api_params['age'] = params['age']
            
            # Performance filtering
            if params.get('min_goals'):
                api_params['min_goals'] = params['min_goals']
            if params.get('min_assists'):
                api_params['min_assists'] = params['min_assists']
            if params.get('min_minutes'):
                api_params['min_minutes'] = params['min_minutes']
            
            # Add intelligent defaults based on query context
            query_lower = intent.original_query.lower()
            
            # For "best" queries, ensure we get enough data to find the actual best
            if any(word in query_lower for word in ['best', 'top', 'highest', 'most']):
                if 'limit' not in api_params:
                    api_params['limit'] = 1000  # Get more data to find the actual best
            
            # For age-specific queries, ensure we have age data
            if any(word in query_lower for word in ['age', 'young', 'old', 'under', 'over']):
                # Age filtering will be handled by the API if supported
                pass
            
            # Get data from API
            response = api_client.get_player_stats(**api_params)
            
            # Process response
            if isinstance(response, list):
                data = response
            elif isinstance(response, dict) and response.get('success'):
                data = response.get('data', [])
            else:
                logger.warning(f"Unexpected API response format: {type(response)}")
                return []
            
            # Post-process for "top X" queries
            if 'top' in intent.original_query.lower() and params.get('limit'):
                data = self._process_top_query(data, intent, params.get('limit'))
            
            return data
        except Exception as e:
            logger.error(f"Error getting player search data: {e}")
            return []
    
    def _get_player_comparison_data(self, intent: QueryIntent) -> List[Dict[str, Any]]:
        """Get player comparison data with intelligent top player detection."""
        try:
            # Get all players for the specified league
            all_players = self._get_player_search_data(intent)
            
            if not all_players:
                return []
            
            # Check if query is asking for "best and second best" or similar
            query_lower = intent.original_query.lower()
            
            if any(phrase in query_lower for phrase in ['best and second best', 'top 2', 'first and second']):
                # Determine the metric to sort by
                sort_metric = self._determine_comparison_metric(query_lower)
                
                # Sort players by the metric and get top 2
                if sort_metric and sort_metric in all_players[0]:
                    sorted_players = sorted(all_players, key=lambda x: x.get(sort_metric, 0), reverse=True)
                    return sorted_players[:2]
            
            # If specific players mentioned, filter by names
            if intent.entities.get('player_name'):
                player_names = intent.entities['player_name'].split(' and ')
                filtered_players = []
                for player in all_players:
                    if any(name.lower() in player.get('player_name', '').lower() for name in player_names):
                        filtered_players.append(player)
                return filtered_players
            
            # Default: return top 5 for comparison
            return all_players[:5]
            
        except Exception as e:
            logger.error(f"Error getting player comparison data: {e}")
            return []
    
    def _determine_comparison_metric(self, query: str) -> Optional[str]:
        """Determine the metric to use for comparison based on query context."""
        query_lower = query.lower()
        
        if 'playmaker' in query_lower or 'assist' in query_lower:
            return 'assists'
        elif 'goal' in query_lower or 'scorer' in query_lower:
            return 'goals'
        elif 'pass' in query_lower:
            return 'passes_completed'
        elif 'tackle' in query_lower:
            return 'tackles'
        elif 'minute' in query_lower:
            return 'minutes'
        elif 'shot' in query_lower:
            return 'shots'
        else:
            # Default to assists for playmaker queries
            return 'assists'
    
    def _get_team_analysis_data(self, intent: QueryIntent) -> List[Dict[str, Any]]:
        """Get team analysis data."""
        # Get players grouped by team
        all_players = self._get_player_search_data(intent)
        
        # Group by team
        team_data = {}
        for player in all_players:
            team = player.get('team_name', 'Unknown')
            if team not in team_data:
                team_data[team] = []
            team_data[team].append(player)
        
        return team_data
    
    def _get_league_analysis_data(self, intent: QueryIntent) -> List[Dict[str, Any]]:
        """Get league analysis data."""
        # Get players grouped by league
        all_players = self._get_player_search_data(intent)
        
        # Group by league
        league_data = {}
        for player in all_players:
            league = player.get('league_name', 'Unknown')
            if league not in league_data:
                league_data[league] = []
            league_data[league].append(player)
        
        return league_data
    
    def _get_advanced_metrics_data(self, intent: QueryIntent) -> List[Dict[str, Any]]:
        """Get advanced metrics data."""
        return self._get_player_search_data(intent)
    
    def _generate_ai_analysis(self, query: str, intent: QueryIntent, data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate AI analysis using Gemini."""
        try:
            # Prepare context for AI
            context = self._prepare_ai_context(query, intent, data)
            
            # Create prompt for AI
            prompt = f"""
{self.system_prompt}

**User Query:** {query}

**Parsed Intent:** {intent.intent} (confidence: {intent.confidence})
**Parameters:** {intent.parameters}
**Advanced Metrics:** {intent.advanced_metrics}
**Visualization Type:** {intent.visualization_type}

**Data Context:**
{context}

Please provide a comprehensive analysis of this query based on the available data. Focus on:
1. Key insights from the data
2. Statistical patterns and trends
3. Tactical and strategic implications
4. Recommendations for further analysis
5. Appropriate visualization suggestions

Respond in the specified JSON format.
"""
            
            # Get AI response
            response = self.model.generate_content(prompt)
            
            # Parse JSON response
            try:
                # Extract JSON from response text
                response_text = response.text
                if '```json' in response_text:
                    json_start = response_text.find('```json') + 7
                    json_end = response_text.find('```', json_start)
                    json_text = response_text[json_start:json_end].strip()
                elif '```' in response_text:
                    json_start = response_text.find('```') + 3
                    json_end = response_text.find('```', json_start)
                    json_text = response_text[json_start:json_end].strip()
                else:
                    json_text = response_text
                
                return json.loads(json_text)
            except json.JSONDecodeError:
                # Fallback to text response
                return {
                    "analysis": response.text,
                    "insights": ["AI analysis generated successfully"],
                    "recommendations": ["Consider exploring the data further"],
                    "visualization_suggestions": {
                        "type": intent.visualization_type or "bar",
                        "parameters": {}
                    },
                    "follow_up_questions": ["Would you like to explore this further?"]
                }
                
        except Exception as e:
            logger.error(f"Error generating AI analysis: {e}")
            return {
                "analysis": f"Analysis generated with some limitations: {str(e)}",
                "insights": ["Data analysis completed"],
                "recommendations": ["Consider refining your query"],
                "visualization_suggestions": {
                    "type": intent.visualization_type or "bar",
                    "parameters": {}
                },
                "follow_up_questions": ["Would you like to try a different approach?"]
            }
    
    def _prepare_ai_context(self, query: str, intent: QueryIntent, data) -> str:
        """Prepare context data for AI analysis."""
        if not data:
            return "No data available for analysis."
        
        try:
            # Convert to DataFrame if it's a list
            if isinstance(data, list):
                df = pd.DataFrame(data)
            elif isinstance(data, pd.DataFrame):
                df = data
            else:
                return f"Unexpected data type: {type(data)}"
            
            # Limit data size for context
            if len(df) > 20:
                df = df.head(20)
            
            # Basic statistics
            stats = {
                "total_players": len(df),
                "leagues": df['league_name'].nunique() if 'league_name' in df.columns else 0,
                "teams": df['team_name'].nunique() if 'team_name' in df.columns else 0,
                "positions": df['position'].nunique() if 'position' in df.columns else 0
            }
            
            # Numeric columns statistics
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                stats["numeric_metrics"] = numeric_cols.tolist()
                stats["sample_data"] = df[numeric_cols].head().to_dict('records')
            
            # Convert back to list for JSON serialization
            sample_data = df.head(5).to_dict('records')
            
            return f"Data Summary: {json.dumps(stats, indent=2)}\n\nSample Data: {json.dumps(sample_data, indent=2)}"
            
        except Exception as e:
            logger.error(f"Error preparing AI context: {e}")
            return f"Data available: {len(data) if hasattr(data, '__len__') else 'unknown'} records (error processing: {str(e)})"
    
    def _create_visualization(self, intent: QueryIntent, data: List[Dict[str, Any]]) -> Optional[go.Figure]:
        """Create visualization based on intent and data."""
        try:
            if not data or not intent.visualization_type:
                return None
            
            # Convert data to DataFrame
            if isinstance(data, list):
                df = pd.DataFrame(data)
            else:
                df = data
            
            # Flatten multi-level columns if present
            if isinstance(df.columns, pd.MultiIndex):
                df.columns = ['_'.join(col).strip() for col in df.columns.values]
            
            viz_type = intent.visualization_type
            
            # Check if we have the required columns for visualization
            if df.empty:
                return None
            
            if viz_type == 'radar':
                # Use first 5 players for radar chart
                radar_data = data[:5] if len(data) >= 5 else data
                return self.visualizer.create_advanced_radar_chart(
                    radar_data, ['goals', 'assists', 'age'], 'Player Comparison'
                )
            elif viz_type == 'bar':
                # Check for required columns
                if 'team_name' in df.columns and 'goals' in df.columns:
                    color_col = 'position' if 'position' in df.columns else None
                    return self.visualizer.create_advanced_bar_chart(
                        df, 'team_name', 'goals', color_col, 'Team Performance'
                    )
                else:
                    # Fallback to first available columns
                    numeric_cols = df.select_dtypes(include=['number']).columns
                    categorical_cols = df.select_dtypes(include=['object', 'category']).columns
                    if len(numeric_cols) > 0 and len(categorical_cols) > 0:
                        return self.visualizer.create_advanced_bar_chart(
                            df, categorical_cols[0], numeric_cols[0], None, 'Performance Analysis'
                        )
            elif viz_type == 'scatter':
                # Check for required columns
                numeric_cols = df.select_dtypes(include=['number']).columns
                categorical_cols = df.select_dtypes(include=['object', 'category']).columns
                if len(numeric_cols) >= 2:
                    size_col = numeric_cols[2] if len(numeric_cols) > 2 else None
                    color_col = categorical_cols[0] if len(categorical_cols) > 0 else None
                    return self.visualizer.create_advanced_scatter_plot(
                        df, numeric_cols[0], numeric_cols[1], size_col, color_col, 'Scatter Analysis'
                    )
            elif viz_type == 'heatmap':
                # Check for required columns
                numeric_cols = df.select_dtypes(include=['number']).columns
                categorical_cols = df.select_dtypes(include=['object', 'category']).columns
                if len(numeric_cols) >= 2 and len(categorical_cols) >= 1:
                    return self.visualizer.create_heatmap_visualization(
                        df, numeric_cols[0], categorical_cols[0], numeric_cols[1], 'Performance Heatmap'
                    )
            elif viz_type == 'pie':
                # Check for required columns
                numeric_cols = df.select_dtypes(include=['number']).columns
                categorical_cols = df.select_dtypes(include=['object', 'category']).columns
                if len(numeric_cols) > 0 and len(categorical_cols) > 0:
                    pie_data = df.groupby(categorical_cols[0])[numeric_cols[0]].sum().reset_index()
                    return self.visualizer.create_advanced_pie_chart(
                        pie_data, numeric_cols[0], categorical_cols[0], 'Distribution Analysis'
                    )
            
            # Default fallback - create a simple bar chart
            numeric_cols = df.select_dtypes(include=['number']).columns
            categorical_cols = df.select_dtypes(include=['object', 'category']).columns
            if len(numeric_cols) > 0 and len(categorical_cols) > 0:
                return self.visualizer.create_advanced_bar_chart(
                    df, categorical_cols[0], numeric_cols[0], None, 'Performance Analysis'
                )
            
            return None
                
        except Exception as e:
            logger.error(f"Error creating visualization: {e}")
            return None
    
    def get_suggested_queries(self) -> List[str]:
        """Get suggested queries for users."""
        return [
            "Show me the top 10 goal scorers in the Premier League",
            "Compare Messi and Ronaldo's performance this season",
            "Which teams have the best defensive record?",
            "Create a radar chart comparing top midfielders",
            "Find players with high xG but low actual goals",
            "Show me the distribution of goals by position",
            "Which league has the most competitive teams?",
            "Analyze the correlation between passes and goals",
            "Find young players with high potential",
            "Show me team formation analysis for top teams"
        ]
    
    def get_available_metrics(self) -> List[str]:
        """Get list of available metrics for analysis."""
        return [
            "goals", "assists", "xG", "xA", "shots", "shots_on_target",
            "passes_completed", "pass_accuracy", "progressive_passes",
            "key_passes", "tackles", "interceptions", "aerial_duels_won",
            "dribbles_completed", "dribble_success_rate", "pressures",
            "through_balls", "crosses", "minutes_played", "age"
        ]
