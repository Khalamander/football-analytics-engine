"""
AI Query Engine for natural language football analytics.
Uses Google Gemini API to process natural language queries and generate responses.
"""
import os
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import google.generativeai as genai
from core.api_client import api_client
from visualization.visualizer import FootballVisualizer

# Set up logging
logger = logging.getLogger(__name__)

class AIQueryEngine:
    """AI-powered query engine for natural language football analytics."""
    
    def __init__(self):
        """Initialize the AI query engine."""
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            logger.warning("GEMINI_API_KEY not found. AI features will be disabled.")
            self.enabled = False
            return
        
        try:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            self.enabled = True
            logger.info("AI Query Engine initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize AI Query Engine: {e}")
            self.enabled = False
    
    def process_query(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Process a natural language query and return structured response.
        
        Args:
            query: Natural language query from user
            context: Additional context (current data, filters, etc.)
            
        Returns:
            Dictionary containing response type, data, and visualization info
        """
        if not self.enabled:
            return {
                "success": False,
                "error": "AI features are disabled. Please set GEMINI_API_KEY environment variable.",
                "response_type": "error"
            }
        
        try:
            # Parse the query to understand intent
            parsed_query = self._parse_query(query, context)
            
            if not parsed_query["success"]:
                return parsed_query
            
            # Execute the query based on intent
            result = self._execute_query(parsed_query)
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing query: {e}")
            return {
                "success": False,
                "error": f"Error processing query: {str(e)}",
                "response_type": "error"
            }
    
    def _parse_query(self, query: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """Parse natural language query to extract intent and parameters."""
        
        # Create a prompt for the AI to parse the query
        prompt = f"""
        You are a football analytics expert. Parse this user query and determine the intent and parameters.
        
        User Query: "{query}"
        
        Available data:
        - 5 major European leagues (Premier League, La Liga, Bundesliga, Serie A, Ligue 1)
        - Player statistics: goals, assists, minutes, shots, xG, xA, passes, tackles, etc.
        - Team statistics: possession, goals for/against, etc.
        - Player attributes: name, position, age, team, league
        
        Response format (JSON):
        {{
            "success": true/false,
            "intent": "player_search|player_comparison|team_analysis|league_analysis|statistics|visualization",
            "action": "get_players|get_teams|get_stats|create_visualization|compare_players",
            "filters": {{
                "league": "league_name or null",
                "position": "position or null", 
                "min_goals": number or null,
                "min_assists": number or null,
                "max_age": number or null,
                "team": "team_name or null",
                "limit": number or 10
            }},
            "comparison": {{
                "players": ["player1", "player2"] or null,
                "teams": ["team1", "team2"] or null
            }},
            "visualization": {{
                "type": "radar|bar|scatter|table|heatmap",
                "metrics": ["metric1", "metric2"] or null
            }},
            "error": "error_message or null"
        }}
        
        Examples:
        - "Who are the top 5 goal scorers in the Premier League?" -> player_search with min_goals filter
        - "Compare Messi and Ronaldo" -> player_comparison
        - "Show me the best defensive midfielders under 25" -> player_search with position and age filters
        - "Which teams have the highest possession?" -> team_analysis
        - "Create a radar chart for top 3 strikers" -> visualization with radar type
        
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
            return {
                "success": True,
                "intent": "player_search",
                "action": "get_players",
                "filters": {"limit": 10},
                "error": None
            }
        except Exception as e:
            logger.error(f"Error parsing query: {e}")
            return {
                "success": False,
                "error": f"Failed to parse query: {str(e)}",
                "response_type": "error"
            }
    
    def _execute_query(self, parsed_query: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the parsed query and return results."""
        
        intent = parsed_query.get("intent")
        action = parsed_query.get("action")
        filters = parsed_query.get("filters", {})
        comparison = parsed_query.get("comparison", {})
        visualization = parsed_query.get("visualization", {})
        
        try:
            if action == "get_players":
                return self._get_players(filters)
            elif action == "get_teams":
                return self._get_teams(filters)
            elif action == "compare_players":
                return self._compare_players(comparison.get("players", []))
            elif action == "create_visualization":
                return self._create_visualization(visualization, filters)
            else:
                return {
                    "success": False,
                    "error": f"Unknown action: {action}",
                    "response_type": "error"
                }
                
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            return {
                "success": False,
                "error": f"Error executing query: {str(e)}",
                "response_type": "error"
            }
    
    def _get_players(self, filters: Dict[str, Any]) -> Dict[str, Any]:
        """Get players based on filters."""
        try:
            # Build API parameters
            params = {}
            if filters.get("league"):
                # Map league names to IDs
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
            if filters.get("max_age"):
                # Note: API doesn't have max_age filter, we'll filter in post-processing
                pass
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
            
            if filters.get("team"):
                players = [p for p in players if filters["team"].lower() in p.get("team_name", "").lower()]
            
            # Sort by goals if looking for top scorers
            if filters.get("min_goals") or "goal" in str(filters).lower():
                players.sort(key=lambda x: x.get("goals", 0), reverse=True)
            
            return {
                "success": True,
                "data": players,
                "response_type": "player_list",
                "count": len(players),
                "message": f"Found {len(players)} players matching your criteria"
            }
            
        except Exception as e:
            logger.error(f"Error getting players: {e}")
            return {
                "success": False,
                "error": f"Error getting players: {str(e)}",
                "response_type": "error"
            }
    
    def _get_teams(self, filters: Dict[str, Any]) -> Dict[str, Any]:
        """Get teams based on filters."""
        try:
            # For now, return a simple team list
            # In a full implementation, you'd query team stats
            return {
                "success": True,
                "data": [],
                "response_type": "team_list",
                "message": "Team analysis not yet implemented"
            }
        except Exception as e:
            logger.error(f"Error getting teams: {e}")
            return {
                "success": False,
                "error": f"Error getting teams: {str(e)}",
                "response_type": "error"
            }
    
    def _compare_players(self, player_names: List[str]) -> Dict[str, Any]:
        """Compare players by name."""
        try:
            if len(player_names) < 2:
                return {
                    "success": False,
                    "error": "Need at least 2 players to compare",
                    "response_type": "error"
                }
            
            # Get all players and filter by names
            all_players = api_client.get_player_stats(limit=1000)
            
            # Handle both list and dict responses
            if isinstance(all_players, dict):
                if not all_players.get("success", True):
                    return all_players
                all_players = all_players.get("data", [])
            elif not isinstance(all_players, list):
                all_players = []
            found_players = []
            
            for name in player_names:
                # Find player by name (case-insensitive partial match)
                for player in all_players:
                    if name.lower() in player.get("player_name", "").lower():
                        found_players.append(player)
                        break
            
            if len(found_players) < 2:
                return {
                    "success": False,
                    "error": f"Could not find enough players. Found: {[p['player_name'] for p in found_players]}",
                    "response_type": "error"
                }
            
            return {
                "success": True,
                "data": found_players,
                "response_type": "player_comparison",
                "count": len(found_players),
                "message": f"Comparing {len(found_players)} players"
            }
            
        except Exception as e:
            logger.error(f"Error comparing players: {e}")
            return {
                "success": False,
                "error": f"Error comparing players: {str(e)}",
                "response_type": "error"
            }
    
    def _create_visualization(self, viz_config: Dict[str, Any], filters: Dict[str, Any]) -> Dict[str, Any]:
        """Create visualization based on configuration."""
        try:
            viz_type = viz_config.get("type", "table")
            metrics = viz_config.get("metrics", [])
            
            # Get data first
            data_response = self._get_players(filters)
            if not data_response.get("success"):
                return data_response
            
            players = data_response["data"]
            
            if not players:
                return {
                    "success": False,
                    "error": "No data available for visualization",
                    "response_type": "error"
                }
            
            # Create visualization
            visualizer = FootballVisualizer()
            
            if viz_type == "radar":
                # Create radar chart for top players
                top_players = players[:3]  # Top 3 players
                chart = visualizer.create_radar_chart(top_players, metrics)
            elif viz_type == "bar":
                # Create bar chart
                chart = visualizer.create_bar_chart(players[:10], "goals", "Goals")
            elif viz_type == "scatter":
                # Create scatter plot
                chart = visualizer.create_scatter_plot(players, "goals", "assists", "Goals vs Assists")
            else:
                # Default to table
                chart = visualizer.create_data_table(players[:20], metrics)
            
            return {
                "success": True,
                "data": players,
                "visualization": chart,
                "response_type": "visualization",
                "viz_type": viz_type,
                "message": f"Created {viz_type} chart with {len(players)} players"
            }
            
        except Exception as e:
            logger.error(f"Error creating visualization: {e}")
            return {
                "success": False,
                "error": f"Error creating visualization: {str(e)}",
                "response_type": "error"
            }
    
    def generate_natural_response(self, query: str, result: Dict[str, Any]) -> str:
        """Generate a natural language response based on the query and result."""
        if not self.enabled:
            return "AI features are currently disabled. Please set up the GEMINI_API_KEY environment variable."
        
        if not result.get("success"):
            return f"I encountered an error: {result.get('error', 'Unknown error')}"
        
        response_type = result.get("response_type")
        data = result.get("data", [])
        count = result.get("count", len(data))
        
        try:
            prompt = f"""
            Generate a natural, conversational response for this football analytics query and result.
            
            Original Query: "{query}"
            Result Type: {response_type}
            Number of Results: {count}
            
            Data Sample (first 3 items):
            {json.dumps(data[:3], indent=2) if data else "No data"}
            
            Write a helpful, engaging response that:
            1. Acknowledges the user's question
            2. Summarizes the key findings
            3. Highlights interesting insights
            4. Suggests follow-up questions if relevant
            
            Keep it conversational and football-focused. Use emojis sparingly.
            """
            
            response = self.model.generate_content(prompt)
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Error generating natural response: {e}")
            return f"Here are the results for your query: {query}\n\nFound {count} results."
