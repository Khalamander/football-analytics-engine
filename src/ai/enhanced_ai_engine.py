"""
Enhanced AI Engine with advanced data access and visualization capabilities.
"""
import os
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import google.generativeai as genai
import pandas as pd
import numpy as np
from core.api_client import api_client
from visualization.advanced_visualizer import AdvancedFootballVisualizer
from .nlp_backend import QueryProcessor

# Set up logging
logger = logging.getLogger(__name__)

class EnhancedAIEngine:
    """Enhanced AI-powered query engine with advanced data access and visualization."""
    
    def __init__(self):
        """Initialize the enhanced AI engine."""
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not found. AI features will be disabled.")
            self.enabled = False
            return
        
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            self.enabled = True
            self.visualizer = AdvancedFootballVisualizer()
            self.query_processor = QueryProcessor()
            logger.info("Enhanced AI Engine initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Enhanced AI Engine: {e}")
            self.enabled = False
    
    def process_query(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a natural language query with enhanced capabilities."""
        if not self.enabled:
            return {
                "success": False,
                "error": "AI features are disabled. Please set GEMINI_API_KEY environment variable.",
                "response_type": "error"
            }
        
        try:
            # Enhanced query parsing with more context
            parsed_query = self._enhanced_parse_query(query, context)
            
            if not parsed_query["success"]:
                return parsed_query
            
            # Execute the query with advanced capabilities
            result = self._execute_enhanced_query(parsed_query)
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "success": False,
                "error": f"Error processing query: {str(e)}",
                "response_type": "error"
            }
    
    def _enhanced_parse_query(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Enhanced query parsing with better context understanding."""
        
        # First, use the NLP backend for basic parsing
        basic_parsed = self.query_processor.parse_query(query)
        
        # Then enhance with AI for better understanding
        prompt = f"""
        You are an expert football analytics AI. Analyze this query and provide enhanced parsing.
        
        User Query: "{query}"
        Basic Parsing: {json.dumps(basic_parsed, indent=2)}
        
        Available Data Context:
        - 5 major European leagues (Premier League, La Liga, Bundesliga, Serie A, Ligue 1)
        - 2,774+ real players with comprehensive statistics
        - Advanced metrics: xG, xA, progressive passes, key passes, pressures, etc.
        - Team statistics and performance data
        - Player attributes: position, age, team, league, nationality
        
        Enhanced Response Format (JSON):
        {{
            "success": true/false,
            "intent": "player_search|player_comparison|team_analysis|league_analysis|advanced_metrics|visualization|insights",
            "action": "get_players|get_teams|get_stats|create_visualization|compare_players|analyze_trends|generate_insights",
            "filters": {{
                "league": "league_name or null",
                "position": "position or null", 
                "min_goals": number or null,
                "min_assists": number or null,
                "max_age": number or null,
                "min_age": number or null,
                "team": "team_name or null",
                "limit": number or 10,
                "advanced_metrics": ["metric1", "metric2"] or null
            }},
            "comparison": {{
                "players": ["player1", "player2"] or null,
                "teams": ["team1", "team2"] or null,
                "leagues": ["league1", "league2"] or null
            }},
            "visualization": {{
                "type": "radar|bar|scatter|heatmap|network|timeline|formation|matrix|pie",
                "metrics": ["metric1", "metric2"] or null,
                "style": "advanced|simple|interactive"
            }},
            "analysis": {{
                "trends": true/false,
                "insights": true/false,
                "predictions": true/false,
                "recommendations": true/false
            }},
            "error": "error_message or null"
        }}
        
        Examples of enhanced queries:
        - "Show me the most progressive midfielders in the Premier League" -> advanced_metrics with progressive_passes
        - "Create a heatmap comparing Messi and Ronaldo's performance" -> visualization with heatmap
        - "Which teams have the best defensive record this season?" -> team_analysis with defensive metrics
        - "Generate insights about the top 5 goal scorers" -> insights with analysis
        - "Show me the formation heatmap for Manchester City" -> visualization with formation
        
        Respond with valid JSON only:
        """
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Clean up the response text to extract JSON
            if "```json" in response_text:
                json_start = response_text.find("```json") + 7
                json_end = response_text.find("```", json_start)
                response_text = response_text[json_start:json_end].strip()
            elif "```" in response_text:
                json_start = response_text.find("```") + 3
                json_end = response_text.find("```", json_start)
                response_text = response_text[json_start:json_end].strip()
            
            parsed = json.loads(response_text)
            return parsed
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing error: {e}")
            logger.error(f"Response text: {response_text}")
            # Fallback to basic parsing
            return basic_parsed
        except Exception as e:
            logger.error(f"Error parsing query: {e}")
            return basic_parsed
    
    def _execute_enhanced_query(self, parsed_query: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the enhanced parsed query."""
        
        intent = parsed_query.get("intent")
        action = parsed_query.get("action")
        filters = parsed_query.get("filters", {})
        comparison = parsed_query.get("comparison", {})
        visualization = parsed_query.get("visualization", {})
        analysis = parsed_query.get("analysis", {})
        
        try:
            if action == "get_players":
                return self._get_enhanced_players(filters)
            elif action == "get_teams":
                return self._get_enhanced_teams(filters)
            elif action == "compare_players":
                return self._compare_enhanced_players(comparison.get("players", []))
            elif action == "create_visualization":
                return self._create_enhanced_visualization(visualization, filters)
            elif action == "analyze_trends":
                return self._analyze_trends(filters)
            elif action == "generate_insights":
                return self._generate_insights(filters, analysis)
            else:
                return {
                    "success": False,
                    "error": f"Unknown action: {action}",
                    "response_type": "error"
                }
                
        except Exception as e:
            logger.error(f"Error executing enhanced query: {e}")
            return {
                "success": False,
                "error": f"Error executing query: {str(e)}",
                "response_type": "error"
            }
    
    def _get_enhanced_players(self, filters: Dict[str, Any]) -> Dict[str, Any]:
        """Get players with enhanced filtering and analysis."""
        try:
            # Build API parameters
            params = {}
            if filters.get("league"):
                league_map = {
                    "Premier League": 3,
                    "La Liga": 4,
                    "Bundesliga": 5,
                    "Serie A": 6,
                    "Ligue 1": 7
                }
                params["league_id"] = league_map.get(filters["league"])
            
            if filters.get("position"):
                params["position"] = filters["position"]
            if filters.get("min_goals"):
                params["min_goals"] = filters["min_goals"]
            if filters.get("min_assists"):
                params["min_assists"] = filters["min_assists"]
            if filters.get("limit"):
                params["limit"] = filters["limit"]
            
            # Get data from API
            players = api_client.get_player_stats(**params)
            
            # Handle both list and dict responses
            if isinstance(players, dict):
                if not players.get("success", True):
                    return players
                players = players.get("data", [])
            elif not isinstance(players, list):
                players = []
            
            # Apply additional filters
            if filters.get("max_age"):
                players = [p for p in players if p.get("age", 0) <= filters["max_age"]]
            
            if filters.get("min_age"):
                players = [p for p in players if p.get("age", 0) >= filters["min_age"]]
            
            if filters.get("team"):
                players = [p for p in players if filters["team"].lower() in p.get("team_name", "").lower()]
            
            # Enhanced sorting based on advanced metrics
            if filters.get("advanced_metrics"):
                players = self._sort_by_advanced_metrics(players, filters["advanced_metrics"])
            elif filters.get("min_goals") or "goal" in str(filters).lower():
                players.sort(key=lambda x: x.get("goals", 0), reverse=True)
            
            # Add advanced analysis
            enhanced_players = self._add_advanced_analysis(players)
            
            return {
                "success": True,
                "data": enhanced_players,
                "response_type": "player_list",
                "count": len(enhanced_players),
                "message": f"Found {len(enhanced_players)} players matching your criteria",
                "analysis": self._generate_player_insights(enhanced_players)
            }
            
        except Exception as e:
            logger.error(f"Error getting enhanced players: {e}")
            return {
                "success": False,
                "error": f"Error getting players: {str(e)}",
                "response_type": "error"
            }
    
    def _create_enhanced_visualization(self, viz_config: Dict[str, Any], filters: Dict[str, Any]) -> Dict[str, Any]:
        """Create enhanced visualizations using the advanced visualizer."""
        try:
            viz_type = viz_config.get("type", "table")
            metrics = viz_config.get("metrics", [])
            style = viz_config.get("style", "advanced")
            
            # Get data first
            data_response = self._get_enhanced_players(filters)
            if not data_response.get("success"):
                return data_response
            
            players = data_response["data"]
            
            if not players:
                return {
                    "success": False,
                    "error": "No data available for visualization",
                    "response_type": "error"
                }
            
            # Create visualization based on type
            if viz_type == "radar":
                chart = self.visualizer.create_advanced_radar_chart(players, metrics)
            elif viz_type == "heatmap":
                # Create a heatmap comparing players and metrics
                df = pd.DataFrame(players)
                if len(metrics) >= 2:
                    chart = self.visualizer.create_heatmap_visualization(
                        df, metrics[0], "player_name", metrics[1]
                    )
                else:
                    chart = self.visualizer.create_advanced_bar_chart(df, "player_name", "goals")
            elif viz_type == "network":
                # Create network visualization
                connections = self._generate_player_connections(players)
                chart = self.visualizer.create_network_visualization(players, connections)
            elif viz_type == "scatter":
                df = pd.DataFrame(players)
                chart = self.visualizer.create_advanced_scatter_plot(
                    df, metrics[0] if metrics else "goals", 
                    metrics[1] if len(metrics) > 1 else "assists",
                    size_col=metrics[2] if len(metrics) > 2 else None
                )
            elif viz_type == "matrix":
                chart = self.visualizer.create_metric_comparison_matrix(players, metrics)
            elif viz_type == "formation":
                # Create formation heatmap for a specific team
                team_players = [p for p in players if p.get("team_name") == filters.get("team", "")]
                if team_players:
                    chart = self.visualizer.create_team_formation_heatmap(
                        {"players": team_players}, formation="4-3-3"
                    )
                else:
                    chart = self.visualizer.create_advanced_bar_chart(
                        pd.DataFrame(players), "player_name", "goals"
                    )
            else:
                # Default to advanced bar chart
                df = pd.DataFrame(players)
                chart = self.visualizer.create_advanced_bar_chart(df, "player_name", "goals")
            
            return {
                "success": True,
                "data": players,
                "visualization": chart,
                "response_type": "visualization",
                "viz_type": viz_type,
                "message": f"Created {viz_type} chart with {len(players)} players"
            }
            
        except Exception as e:
            logger.error(f"Error creating enhanced visualization: {e}")
            return {
                "success": False,
                "error": f"Error creating visualization: {str(e)}",
                "response_type": "error"
            }
    
    def _sort_by_advanced_metrics(self, players: List[Dict], metrics: List[str]) -> List[Dict]:
        """Sort players by advanced metrics."""
        def sort_key(player):
            score = 0
            for metric in metrics:
                value = player.get(metric, 0)
                if isinstance(value, (int, float)):
                    score += value
            return score
        
        return sorted(players, key=sort_key, reverse=True)
    
    def _add_advanced_analysis(self, players: List[Dict]) -> List[Dict]:
        """Add advanced analysis to player data."""
        enhanced_players = []
        
        for player in players:
            enhanced_player = player.copy()
            
            # Calculate advanced metrics
            goals = player.get("goals", 0)
            assists = player.get("assists", 0)
            matches = player.get("matches_played", 1)
            minutes = player.get("minutes_played", 1)
            
            # Goals per 90 minutes
            enhanced_player["goals_per_90"] = (goals * 90) / minutes if minutes > 0 else 0
            
            # Assists per 90 minutes
            enhanced_player["assists_per_90"] = (assists * 90) / minutes if minutes > 0 else 0
            
            # Goals + Assists per 90
            enhanced_player["goal_contributions_per_90"] = enhanced_player["goals_per_90"] + enhanced_player["assists_per_90"]
            
            # Performance rating (simplified)
            enhanced_player["performance_rating"] = min(10, (goals * 2 + assists * 1.5) / matches)
            
            enhanced_players.append(enhanced_player)
        
        return enhanced_players
    
    def _generate_player_insights(self, players: List[Dict]) -> Dict[str, Any]:
        """Generate insights about the player data."""
        if not players:
            return {}
        
        insights = {
            "total_players": len(players),
            "top_scorer": max(players, key=lambda x: x.get("goals", 0)),
            "top_assist_provider": max(players, key=lambda x: x.get("assists", 0)),
            "youngest_player": min(players, key=lambda x: x.get("age", 100)),
            "oldest_player": max(players, key=lambda x: x.get("age", 0)),
            "average_goals": np.mean([p.get("goals", 0) for p in players]),
            "average_assists": np.mean([p.get("assists", 0) for p in players]),
            "teams_represented": len(set(p.get("team_name", "") for p in players)),
            "leagues_represented": len(set(p.get("league_name", "") for p in players))
        }
        
        return insights
    
    def _generate_player_connections(self, players: List[Dict]) -> List[Tuple[str, str, float]]:
        """Generate connections between players for network visualization."""
        connections = []
        
        # Simple connection logic based on team and position
        for i, player1 in enumerate(players):
            for j, player2 in enumerate(players[i+1:], i+1):
                if player1.get("team_name") == player2.get("team_name"):
                    # Same team - strong connection
                    weight = 0.8
                elif player1.get("position") == player2.get("position"):
                    # Same position - medium connection
                    weight = 0.5
                else:
                    # Different team and position - weak connection
                    weight = 0.2
                
                connections.append((
                    player1.get("player_name", f"Player {i}"),
                    player2.get("player_name", f"Player {j}"),
                    weight
                ))
        
        return connections
    
    def _analyze_trends(self, filters: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze trends in the data."""
        # This would implement trend analysis
        return {
            "success": True,
            "data": [],
            "response_type": "trend_analysis",
            "message": "Trend analysis not yet implemented"
        }
    
    def _generate_insights(self, filters: Dict[str, Any], analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate AI-powered insights about the data."""
        # Get the data first
        data_response = self._get_enhanced_players(filters)
        if not data_response.get("success"):
            return data_response
        
        players = data_response["data"]
        insights = data_response.get("analysis", {})
        
        # Generate AI insights
        prompt = f"""
        Analyze this football data and provide insights:
        
        Data: {json.dumps(players[:10], indent=2)}  # First 10 players
        Basic Analysis: {json.dumps(insights, indent=2)}
        
        Provide insights about:
        1. Key patterns and trends
        2. Standout performers
        3. Interesting statistics
        4. Recommendations for further analysis
        
        Format as a structured response with clear sections.
        """
        
        try:
            response = self.model.generate_content(prompt)
            ai_insights = response.text.strip()
        except Exception as e:
            ai_insights = f"Error generating AI insights: {str(e)}"
        
        return {
            "success": True,
            "data": players,
            "insights": insights,
            "ai_insights": ai_insights,
            "response_type": "insights",
            "message": "Generated insights and analysis"
        }
    
    def generate_natural_response(self, query: str, result: Dict[str, Any]) -> str:
        """Generate a natural language response with enhanced context."""
        if not self.enabled:
            return "AI features are currently disabled. Please set up the GEMINI_API_KEY environment variable."
        
        if not result.get("success"):
            return f"I encountered an error: {result.get('error', 'Unknown error')}"
        
        response_type = result.get("response_type")
        data = result.get("data", [])
        count = result.get("count", len(data))
        analysis = result.get("analysis", {})
        ai_insights = result.get("ai_insights", "")
        
        try:
            prompt = f"""
            Generate a comprehensive, engaging response for this football analytics query and result.
            
            Original Query: "{query}"
            Result Type: {response_type}
            Number of Results: {count}
            
            Data Sample (first 5 items):
            {json.dumps(data[:5], indent=2) if data else "No data"}
            
            Analysis Data:
            {json.dumps(analysis, indent=2) if analysis else "No analysis"}
            
            AI Insights:
            {ai_insights if ai_insights else "No AI insights"}
            
            Write a comprehensive response that:
            1. Acknowledges the user's question with enthusiasm
            2. Summarizes the key findings with specific numbers and names
            3. Highlights the most interesting insights and patterns
            4. Provides context about what the data means
            5. Suggests follow-up questions or deeper analysis
            6. Uses football terminology appropriately
            7. Makes the data accessible and engaging
            
            Keep it conversational, informative, and football-focused. Use emojis sparingly but effectively.
            """
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error generating natural response: {e}")
            return f"Here are the results for your query: {query}\n\nFound {count} results with detailed analysis."
