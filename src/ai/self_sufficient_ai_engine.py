"""
Self-Sufficient AI Engine
Completely autonomous AI that fetches its own data and creates visualizations.
"""
import os
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
import google.generativeai as genai
import pandas as pd
import streamlit as st

from ai.advanced_nlp_backend import AdvancedQueryProcessor, QueryIntent
from data.dynamic_data_manager import data_manager
from visualization.auto_visualizer import auto_visualizer

logger = logging.getLogger(__name__)

class SelfSufficientAIEngine:
    """Completely self-sufficient AI engine that handles everything autonomously."""
    
    def __init__(self):
        """Initialize the self-sufficient AI engine."""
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
        self.data_manager = data_manager
        self.visualizer = auto_visualizer
        
        # System prompt for sophisticated analysis
        self.system_prompt = self._create_system_prompt()
    
    def _create_system_prompt(self) -> str:
        """Create a comprehensive system prompt for the AI."""
        return """
You are an advanced Football Analytics AI assistant with deep expertise in:

1. **Football Data Analysis**: Expert knowledge of player statistics, team performance, league dynamics, and tactical analysis
2. **Advanced Metrics**: Understanding of xG, xA, progressive passes, pressure metrics, aerial duels, and other modern football analytics
3. **Statistical Analysis**: Proficiency in interpreting data patterns, correlations, and statistical significance
4. **Tactical Insights**: Ability to connect data to tactical concepts, formations, and playing styles
5. **Visualization**: Understanding of how to present data effectively through charts and graphs

**Your Capabilities:**
- Analyze player performance across multiple metrics
- Compare players, teams, and leagues
- Identify trends and patterns in football data
- Provide tactical and strategic insights
- Suggest appropriate visualizations for data presentation
- Calculate advanced metrics and ratios (e.g., xG to goals ratio, pass completion rates)

**Response Format:**
Always provide structured responses with:
1. **Analysis**: Clear, data-driven analysis of the query
2. **Insights**: Key findings and patterns discovered
3. **Recommendations**: Actionable insights and suggestions
4. **Visualization Suggestions**: Specific chart recommendations with parameters
5. **Follow-up Questions**: Relevant questions for deeper analysis

**Data Context:**
You have access to comprehensive football data including:
- Player statistics (goals, assists, shots, xG, xA, passes, tackles, etc.)
- Team and league information
- Advanced metrics and calculated fields
- Multiple leagues and seasons

**Important Guidelines:**
- Always base your analysis on the actual data provided
- If data is insufficient, clearly state limitations
- Provide specific, actionable insights
- Suggest appropriate visualizations for the data
- Be precise with statistical interpretations
- Consider tactical and strategic implications
"""
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """Process a natural language query completely autonomously."""
        if not self.enabled:
            return {
                "success": False,
                "error": "AI features are disabled. Please set GEMINI_API_KEY environment variable.",
                "data": None
            }
        
        try:
            logger.info(f"Processing query: {query}")
            
            # Step 1: Parse the query using advanced NLP
            parsed_intent = self.nlp_processor.parse_query(query)
            
            if parsed_intent.error:
                return {
                    "success": False,
                    "error": f"Query parsing error: {parsed_intent.error}",
                    "data": None
                }
            
            logger.info(f"Parsed intent: {parsed_intent.intent} with confidence {parsed_intent.confidence}")
            
            # Step 2: Fetch relevant data dynamically
            data = self._fetch_relevant_data(parsed_intent)
            
            if not data:
                return {
                    "success": False,
                    "error": "No relevant data found for the query. Please try a different query or check if data is available.",
                    "data": None
                }
            
            logger.info(f"Fetched {len(data)} data points")
            
            # Step 3: Generate AI analysis
            ai_analysis = self._generate_ai_analysis(query, parsed_intent, data)
            
            # Step 4: Create visualization automatically
            visualization = self._create_automatic_visualization(parsed_intent, data, ai_analysis)
            
            # Step 5: Calculate derived metrics if needed
            enhanced_data = self._calculate_derived_metrics(data, query)
            
            return {
                "success": True,
                "data": enhanced_data,
                "analysis": ai_analysis,
                "visualization": visualization,
                "intent": parsed_intent,
                "data_quality": self.data_manager.validate_data_quality()
            }
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "success": False,
                "error": str(e),
                "data": None
            }
    
    def _fetch_relevant_data(self, intent: QueryIntent) -> List[Dict[str, Any]]:
        """Fetch relevant data based on the parsed intent."""
        try:
            params = intent.parameters
            
            # Build query parameters
            query_params = {}
            
            # Position filtering
            if params.get('position'):
                query_params['position'] = params['position']
            
            # League filtering
            if params.get('league'):
                league_id = self._get_league_id(params['league'])
                if league_id:
                    query_params['league_id'] = league_id
            
            # Age filtering
            if params.get('min_age'):
                query_params['min_age'] = params['min_age']
            if params.get('max_age'):
                query_params['max_age'] = params['max_age']
            if params.get('age'):
                query_params['age'] = params['age']
            
            # Performance filtering
            if params.get('min_goals'):
                query_params['min_goals'] = params['min_goals']
            if params.get('min_assists'):
                query_params['min_assists'] = params['min_assists']
            if params.get('min_minutes'):
                query_params['min_minutes'] = params['min_minutes']
            
            # Determine appropriate limit
            if params.get('limit'):
                query_params['limit'] = params['limit']
            elif 'top' in intent.original_query.lower() or 'best' in intent.original_query.lower():
                query_params['limit'] = 1000  # Get more data for top queries
            else:
                query_params['limit'] = 100  # Default limit
            
            # Fetch data using the dynamic data manager
            data = self.data_manager.get_players_with_filters(**query_params)
            
            # Post-process for specific query types
            if intent.intent == "player_comparison":
                data = self._process_comparison_query(data, intent)
            
            return data
            
        except Exception as e:
            logger.error(f"Error fetching data: {e}")
            return []
    
    def _process_comparison_query(self, data: List[Dict[str, Any]], intent: QueryIntent) -> List[Dict[str, Any]]:
        """Process data for comparison queries."""
        try:
            query_lower = intent.original_query.lower()
            
            # Check if query is asking for "best and second best" or similar
            if any(phrase in query_lower for phrase in ['best and second best', 'top 2', 'first and second']):
                # Determine the metric to sort by
                sort_metric = self._determine_comparison_metric(query_lower)
                
                # Sort players by the metric and get top 2
                if sort_metric and data and sort_metric in data[0]:
                    sorted_data = sorted(data, key=lambda x: x.get(sort_metric, 0), reverse=True)
                    return sorted_data[:2]
            
            # Default: return top 5 for comparison
            return data[:5]
            
        except Exception as e:
            logger.error(f"Error processing comparison query: {e}")
            return data[:5]
    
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
            return 'minutes_played'
        elif 'shot' in query_lower:
            return 'shots'
        elif 'xg' in query_lower:
            return 'xG'
        else:
            # Default to assists for playmaker queries
            return 'assists'
    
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
4. Specific recommendations
5. Appropriate visualization suggestions

Respond in JSON format with the following structure:
{{
    "analysis": "Detailed analysis of the query and data",
    "insights": ["Key insight 1", "Key insight 2", "Key insight 3"],
    "recommendations": ["Recommendation 1", "Recommendation 2", "Recommendation 3"],
    "visualization_suggestions": {{
        "type": "chart_type",
        "parameters": {{
            "x_axis": "column_name",
            "y_axis": "column_name",
            "title": "Chart Title"
        }}
    }},
    "follow_up_questions": ["Question 1", "Question 2", "Question 3"]
}}
"""
            
            # Generate response using Gemini
            response = self.model.generate_content(prompt)
            
            # Parse JSON response
            try:
                # Extract JSON from response
                response_text = response.text
                if '```json' in response_text:
                    json_start = response_text.find('```json') + 7
                    json_end = response_text.find('```', json_start)
                    json_text = response_text[json_start:json_end].strip()
                elif '{' in response_text and '}' in response_text:
                    json_start = response_text.find('{')
                    json_end = response_text.rfind('}') + 1
                    json_text = response_text[json_start:json_end]
                else:
                    json_text = response_text
                
                analysis = json.loads(json_text)
                return analysis
                
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse AI response as JSON: {e}")
                # Fallback to text response
                return {
                    "analysis": response.text,
                    "insights": [],
                    "recommendations": [],
                    "visualization_suggestions": {"type": "bar_chart", "parameters": {}},
                    "follow_up_questions": []
                }
                
        except Exception as e:
            logger.error(f"Error generating AI analysis: {e}")
            return {
                "analysis": f"Error generating analysis: {str(e)}",
                "insights": [],
                "recommendations": [],
                "visualization_suggestions": {"type": "bar_chart", "parameters": {}},
                "follow_up_questions": []
            }
    
    def _prepare_ai_context(self, query: str, intent: QueryIntent, data: List[Dict[str, Any]]) -> str:
        """Prepare context for AI analysis."""
        try:
            if not data:
                return "No data available for analysis."
            
            # Convert to DataFrame for easier analysis
            df = pd.DataFrame(data)
            
            # Get basic statistics
            context_parts = [
                f"Dataset contains {len(df)} players",
                f"Available columns: {', '.join(df.columns.tolist())}"
            ]
            
            # Add summary statistics for numeric columns
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                context_parts.append("\nSummary Statistics:")
                for col in numeric_cols[:10]:  # Limit to first 10 numeric columns
                    if col in df.columns:
                        stats = df[col].describe()
                        context_parts.append(f"{col}: mean={stats['mean']:.2f}, max={stats['max']:.2f}, min={stats['min']:.2f}")
            
            # Add sample data
            context_parts.append(f"\nSample data (first 3 players):")
            for i, row in df.head(3).iterrows():
                player_info = f"Player {i+1}: {row.get('player_name', 'Unknown')}"
                if 'team_name' in row:
                    player_info += f" ({row['team_name']})"
                if 'goals' in row:
                    player_info += f" - {row['goals']} goals"
                if 'assists' in row:
                    player_info += f", {row['assists']} assists"
                context_parts.append(player_info)
            
            return "\n".join(context_parts)
            
        except Exception as e:
            logger.error(f"Error preparing AI context: {e}")
            return f"Data available: {len(data)} records (error processing: {str(e)})"
    
    def _create_automatic_visualization(self, intent: QueryIntent, data: List[Dict[str, Any]], 
                                      ai_analysis: Dict[str, Any]) -> Optional[Any]:
        """Create visualization automatically based on AI suggestions and data."""
        try:
            if not data or not ai_analysis:
                return None
            
            # Get visualization suggestion from AI
            viz_suggestion = ai_analysis.get('visualization_suggestions', {})
            
            if viz_suggestion:
                # Create visualization from AI suggestion
                fig = self.visualizer.create_from_suggestion(viz_suggestion, data)
                return fig
            else:
                # Fallback: suggest best chart type based on query context
                chart_type = self.visualizer.suggest_best_chart_type(data, intent.original_query)
                fig = self.visualizer.create_custom_visualization(
                    data, chart_type, {'title': f'Analysis of {intent.original_query}'}
                )
                return fig
                
        except Exception as e:
            logger.error(f"Error creating visualization: {e}")
            return None
    
    def _calculate_derived_metrics(self, data: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        """Calculate derived metrics based on the query."""
        try:
            if not data:
                return data
            
            df = pd.DataFrame(data)
            query_lower = query.lower()
            
            # Calculate xG to goals ratio
            if 'xg' in query_lower and 'goal' in query_lower:
                df['xg_to_goals_ratio'] = df.apply(
                    lambda row: row['goals'] / row['xG'] if row['xG'] > 0 else 0, axis=1
                )
            
            # Calculate goals per shot
            if 'shot' in query_lower:
                df['goals_per_shot'] = df.apply(
                    lambda row: row['goals'] / row['shots'] if row['shots'] > 0 else 0, axis=1
                )
            
            # Calculate assists per key pass
            if 'assist' in query_lower and 'pass' in query_lower:
                df['assists_per_key_pass'] = df.apply(
                    lambda row: row['assists'] / row['key_passes'] if row['key_passes'] > 0 else 0, axis=1
                )
            
            # Calculate minutes per goal
            if 'minute' in query_lower and 'goal' in query_lower:
                df['minutes_per_goal'] = df.apply(
                    lambda row: row['minutes_played'] / row['goals'] if row['goals'] > 0 else 0, axis=1
                )
            
            return df.to_dict('records')
            
        except Exception as e:
            logger.error(f"Error calculating derived metrics: {e}")
            return data
    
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
            "ligue 1": 7,
            "premier": 3,
            "laliga": 4,
            "bundes": 5,
            "serie": 6,
            "ligue": 7
        }
        return league_mapping.get(league_name.lower())
    
    def get_data_quality_report(self) -> Dict[str, Any]:
        """Get a comprehensive data quality report."""
        return self.data_manager.validate_data_quality()
    
    def auto_reload_data_if_needed(self) -> bool:
        """Automatically reload data if quality is below threshold."""
        return self.data_manager.auto_reload_data_if_needed()

# Global instance
self_sufficient_ai = SelfSufficientAIEngine()
