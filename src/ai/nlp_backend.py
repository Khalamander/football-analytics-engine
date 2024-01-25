"""
NLP Backend for query processing and SQL generation.
Handles query parsing, intent recognition, and response generation.
"""
import re
import json
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

# Set up logging
logger = logging.getLogger(__name__)

class QueryProcessor:
    """Processes natural language queries for football analytics."""
    
    def __init__(self):
        """Initialize the query processor."""
        self.intent_patterns = {
            "player_search": [
                r"who are the (top|best) (\d+)?\s*(goal scorers|scorers|players)",
                r"show me (top|best) (\d+)?\s*(players|goal scorers)",
                r"find (players|goal scorers) (with|having) (\d+)\+ goals",
                r"best (strikers|midfielders|defenders|goalkeepers)",
                r"players under (\d+)",
                r"youngest players",
                r"oldest players"
            ],
            "player_comparison": [
                r"compare (.+) and (.+)",
                r"who is better between (.+) and (.+)",
                r"(.+) vs (.+)",
                r"difference between (.+) and (.+)"
            ],
            "team_analysis": [
                r"which teams have (highest|most) (.+)",
                r"best teams in (.+)",
                r"team with (highest|most) (.+)",
                r"worst teams",
                r"top teams"
            ],
            "league_analysis": [
                r"best league",
                r"which league has (most|highest) (.+)",
                r"compare leagues",
                r"league statistics"
            ],
            "statistics": [
                r"statistics for (.+)",
                r"stats of (.+)",
                r"performance of (.+)",
                r"how many (.+) does (.+) have"
            ],
            "visualization": [
                r"create (a|an) (.+) chart",
                r"show (a|an) (.+) graph",
                r"visualize (.+)",
                r"plot (.+)"
            ]
        }
        
        self.league_keywords = {
            "premier league": "Premier League",
            "la liga": "La Liga", 
            "bundesliga": "Bundesliga",
            "serie a": "Serie A",
            "ligue 1": "Ligue 1",
            "english": "Premier League",
            "spanish": "La Liga",
            "german": "Bundesliga",
            "italian": "Serie A",
            "french": "Ligue 1"
        }
        
        self.position_keywords = {
            "striker": "ST",
            "forward": "FW", 
            "winger": "FW",
            "midfielder": "CM",
            "defensive midfielder": "DM",
            "attacking midfielder": "AM",
            "defender": "DF",
            "center back": "CB",
            "full back": "FB",
            "goalkeeper": "GK"
        }
        
        self.stat_keywords = {
            "goals": "goals",
            "assists": "assists", 
            "goals and assists": "goals + assists",
            "minutes": "minutes_played",
            "shots": "shots",
            "passes": "passes_completed",
            "tackles": "tackles",
            "interceptions": "interceptions",
            "possession": "possession"
        }
    
    def parse_query(self, query: str) -> Dict[str, Any]:
        """
        Parse a natural language query to extract intent and parameters.
        
        Args:
            query: Natural language query string
            
        Returns:
            Dictionary containing parsed intent and parameters
        """
        query_lower = query.lower().strip()
        
        # Detect intent
        intent = self._detect_intent(query_lower)
        
        # Extract parameters based on intent
        params = self._extract_parameters(query_lower, intent)
        
        return {
            "original_query": query,
            "intent": intent,
            "parameters": params,
            "confidence": self._calculate_confidence(query_lower, intent)
        }
    
    def _detect_intent(self, query: str) -> str:
        """Detect the intent of the query."""
        for intent, patterns in self.intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query, re.IGNORECASE):
                    return intent
        
        # Default to player search if no clear intent
        return "player_search"
    
    def _extract_parameters(self, query: str, intent: str) -> Dict[str, Any]:
        """Extract parameters based on intent."""
        params = {}
        
        # Extract league
        for keyword, league in self.league_keywords.items():
            if keyword in query:
                params["league"] = league
                break
        
        # Extract position
        for keyword, position in self.position_keywords.items():
            if keyword in query:
                params["position"] = position
                break
        
        # Extract numbers (limits, ages, stats)
        numbers = re.findall(r'\d+', query)
        if numbers:
            # Try to determine what the number represents
            if "top" in query or "best" in query:
                params["limit"] = int(numbers[0])
            elif "under" in query or "younger" in query:
                params["max_age"] = int(numbers[0])
            elif "over" in query or "older" in query:
                params["min_age"] = int(numbers[0])
            elif "goals" in query:
                params["min_goals"] = int(numbers[0])
            elif "assists" in query:
                params["min_assists"] = int(numbers[0])
        
        # Extract player names for comparison
        if intent == "player_comparison":
            # Look for "and", "vs", "between" patterns
            if " and " in query:
                parts = query.split(" and ")
                if len(parts) == 2:
                    params["players"] = [part.strip() for part in parts]
            elif " vs " in query:
                parts = query.split(" vs ")
                if len(parts) == 2:
                    params["players"] = [part.strip() for part in parts]
            elif " between " in query:
                # Extract names between "between" and "and"
                match = re.search(r"between (.+) and (.+)", query)
                if match:
                    params["players"] = [match.group(1).strip(), match.group(2).strip()]
        
        # Extract visualization type
        if intent == "visualization":
            if "radar" in query:
                params["viz_type"] = "radar"
            elif "bar" in query:
                params["viz_type"] = "bar"
            elif "scatter" in query:
                params["viz_type"] = "scatter"
            elif "table" in query:
                params["viz_type"] = "table"
            else:
                params["viz_type"] = "table"  # default
        
        # Extract metrics for visualization
        metrics = []
        for keyword, stat in self.stat_keywords.items():
            if keyword in query:
                metrics.append(stat)
        if metrics:
            params["metrics"] = metrics
        
        return params
    
    def _calculate_confidence(self, query: str, intent: str) -> float:
        """Calculate confidence score for the parsed query."""
        confidence = 0.5  # Base confidence
        
        # Increase confidence based on specific patterns
        if intent == "player_search":
            if any(word in query for word in ["top", "best", "who", "show"]):
                confidence += 0.3
            if any(word in query for word in ["goals", "assists", "players"]):
                confidence += 0.2
        
        elif intent == "player_comparison":
            if any(word in query for word in ["compare", "vs", "between", "better"]):
                confidence += 0.4
            if " and " in query or " vs " in query:
                confidence += 0.3
        
        elif intent == "team_analysis":
            if any(word in query for word in ["teams", "team", "which"]):
                confidence += 0.3
            if any(word in query for word in ["best", "worst", "highest", "most"]):
                confidence += 0.2
        
        elif intent == "visualization":
            if any(word in query for word in ["chart", "graph", "visualize", "plot"]):
                confidence += 0.4
            if any(word in query for word in ["radar", "bar", "scatter", "table"]):
                confidence += 0.2
        
        return min(confidence, 1.0)
    
    def generate_sql_query(self, parsed_query: Dict[str, Any]) -> str:
        """
        Generate SQL query based on parsed parameters.
        Note: This is a simplified version. In practice, you'd use an ORM.
        """
        intent = parsed_query["intent"]
        params = parsed_query["parameters"]
        
        if intent == "player_search":
            return self._generate_player_search_sql(params)
        elif intent == "player_comparison":
            return self._generate_player_comparison_sql(params)
        elif intent == "team_analysis":
            return self._generate_team_analysis_sql(params)
        else:
            return "SELECT * FROM players LIMIT 10"
    
    def _generate_player_search_sql(self, params: Dict[str, Any]) -> str:
        """Generate SQL for player search."""
        sql = """
        SELECT p.name, p.position, p.age, t.name as team_name, l.name as league_name,
               ps.goals, ps.assists, ps.minutes_played, ps.shots, ps.passes_completed
        FROM players p
        JOIN teams t ON p.team_id = t.id
        JOIN leagues l ON p.league_id = l.id
        JOIN player_stats ps ON p.id = ps.player_id
        WHERE 1=1
        """
        
        if params.get("league"):
            sql += f" AND l.name = '{params['league']}'"
        
        if params.get("position"):
            sql += f" AND p.position = '{params['position']}'"
        
        if params.get("min_goals"):
            sql += f" AND ps.goals >= {params['min_goals']}"
        
        if params.get("min_assists"):
            sql += f" AND ps.assists >= {params['min_assists']}"
        
        if params.get("max_age"):
            sql += f" AND p.age <= {params['max_age']}"
        
        if params.get("min_age"):
            sql += f" AND p.age >= {params['min_age']}"
        
        # Order by goals by default
        sql += " ORDER BY ps.goals DESC"
        
        if params.get("limit"):
            sql += f" LIMIT {params['limit']}"
        else:
            sql += " LIMIT 10"
        
        return sql
    
    def _generate_player_comparison_sql(self, params: Dict[str, Any]) -> str:
        """Generate SQL for player comparison."""
        players = params.get("players", [])
        if not players:
            return "SELECT * FROM players LIMIT 2"
        
        # This is simplified - in practice you'd use parameterized queries
        player_names = "', '".join(players)
        return f"""
        SELECT p.name, p.position, p.age, t.name as team_name, l.name as league_name,
               ps.goals, ps.assists, ps.minutes_played, ps.shots, ps.passes_completed
        FROM players p
        JOIN teams t ON p.team_id = t.id
        JOIN leagues l ON p.league_id = l.id
        JOIN player_stats ps ON p.id = ps.player_id
        WHERE p.name IN ('{player_names}')
        ORDER BY ps.goals DESC
        """
    
    def _generate_team_analysis_sql(self, params: Dict[str, Any]) -> str:
        """Generate SQL for team analysis."""
        return """
        SELECT t.name as team_name, l.name as league_name,
               AVG(ps.goals) as avg_goals, AVG(ps.assists) as avg_assists,
               AVG(ps.passes_completed) as avg_passes
        FROM teams t
        JOIN leagues l ON t.league_id = l.id
        JOIN players p ON t.id = p.team_id
        JOIN player_stats ps ON p.id = ps.player_id
        GROUP BY t.id, t.name, l.name
        ORDER BY avg_goals DESC
        LIMIT 10
        """
    
    def suggest_follow_up_questions(self, parsed_query: Dict[str, Any], results_count: int) -> List[str]:
        """Suggest follow-up questions based on the query and results."""
        intent = parsed_query["intent"]
        params = parsed_query["parameters"]
        
        suggestions = []
        
        if intent == "player_search":
            if results_count > 0:
                suggestions.extend([
                    "Show me their detailed statistics",
                    "Create a comparison chart",
                    "Who are the top assist providers?",
                    "Compare with players from other leagues"
                ])
            else:
                suggestions.extend([
                    "Try a different league",
                    "Remove some filters",
                    "Show me all players"
                ])
        
        elif intent == "player_comparison":
            suggestions.extend([
                "Create a radar chart comparison",
                "Show me their team statistics",
                "Compare their performance over time",
                "Who else is similar to these players?"
            ])
        
        elif intent == "team_analysis":
            suggestions.extend([
                "Show me their best players",
                "Compare with other teams",
                "Create a team performance chart",
                "Which league are they in?"
            ])
        
        return suggestions[:3]  # Return top 3 suggestions
