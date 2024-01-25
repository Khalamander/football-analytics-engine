"""
Advanced NLP Backend for Football Analytics Engine
Handles sophisticated natural language query processing, intent recognition, and visualization selection.
"""
import re
import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
import json

# Set up logging
logger = logging.getLogger(__name__)

@dataclass
class QueryIntent:
    """Represents the parsed intent of a user query."""
    intent: str
    confidence: float
    entities: Dict[str, Any]
    parameters: Dict[str, Any]
    original_query: str = ""
    visualization_type: Optional[str] = None
    advanced_metrics: List[str] = None
    filters: Dict[str, Any] = None
    error: Optional[str] = None

class AdvancedQueryProcessor:
    """Advanced processor for natural language queries with sophisticated intent recognition."""
    
    def __init__(self):
        """Initialize the advanced query processor."""
        self.intent_patterns = {
            'player_search': [
                r'find.*player', r'show.*player', r'who.*player', r'list.*player',
                r'search.*player', r'get.*player', r'display.*player', r'retrieve.*player',
                r'which.*player', r'player.*with', r'players.*who', r'best.*player',
                r'top.*player', r'worst.*player', r'youngest.*player', r'oldest.*player'
            ],
            'player_comparison': [
                r'compare.*player', r'player.*vs.*player', r'difference.*between.*player',
                r'player.*comparison', r'compare.*players', r'versus', r'vs\.',
                r'head.*to.*head', r'player.*against.*player', r'who.*better',
                r'which.*player.*better', r'compare.*best.*and.*second.*best',
                r'compare.*top.*players', r'best.*and.*second.*best', r'compare.*playmakers',
                r'compare.*goal.*scorers', r'compare.*assist.*makers', r'compare.*passers'
            ],
            'team_analysis': [
                r'team.*performance', r'team.*stats', r'team.*analysis', r'which.*team',
                r'team.*comparison', r'team.*data', r'team.*metrics', r'team.*record',
                r'best.*team', r'worst.*team', r'team.*ranking', r'team.*formation',
                r'team.*tactics', r'team.*strategy'
            ],
            'league_analysis': [
                r'league.*stats', r'league.*analysis', r'which.*league', r'league.*comparison',
                r'league.*data', r'league.*metrics', r'league.*performance', r'league.*ranking',
                r'best.*league', r'worst.*league', r'league.*standings'
            ],
            'advanced_metrics': [
                r'progressive.*pass', r'expected.*goal', r'xG', r'xA', r'key.*pass',
                r'pressure', r'aerial.*duel', r'tackle.*success', r'pass.*accuracy',
                r'possession', r'defensive.*action', r'through.*ball', r'cross',
                r'expected.*assist', r'xG.*chain', r'xG.*buildup', r'progressive.*carry'
            ],
            'visualization': [
                r'create.*chart', r'show.*graph', r'visualize', r'plot', r'chart',
                r'graph', r'display.*chart', r'generate.*visualization', r'draw.*chart',
                r'create.*visualization', r'show.*visualization', r'create.*radar',
                r'create.*heatmap', r'create.*scatter', r'create.*bar.*chart'
            ],
            'insights': [
                r'insight', r'analysis', r'pattern', r'trend', r'recommendation',
                r'prediction', r'forecast', r'what.*if', r'why', r'how.*come',
                r'explain', r'understand', r'breakdown', r'interpretation'
            ],
            'statistical_analysis': [
                r'statistic', r'correlation', r'relationship', r'association',
                r'correlate', r'statistical', r'analysis', r'regression',
                r'correlation.*between', r'relationship.*between'
            ],
            'performance_trends': [
                r'performance.*over.*time', r'trend.*analysis', r'performance.*timeline',
                r'how.*performance.*changed', r'performance.*evolution', r'timeline'
            ]
        }
        
        self.entity_patterns = {
            'player_name': [
                r'player\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+player',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+vs\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+and\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)'
            ],
            'team_name': [
                r'team\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+team',
                r'from\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+players'
            ],
            'league_name': [
                r'league\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+league',
                r'in\s+the\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'from\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
                r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+players'
            ],
            'position': [
                r'position\s+([A-Za-z\s\'-]+)',
                r'([A-Za-z\s\'-]+)\s+position',
                r'([A-Za-z\s\'-]+)\s+player',
                r'([A-Za-z\s\'-]+)\s+role',
                r'([A-Za-z\s\'-]+)\s+midfielder',
                r'([A-Za-z\s\'-]+)\s+striker',
                r'([A-Za-z\s\'-]+)\s+defender'
            ],
            'metric': [
                r'([A-Za-z\s\'-]+)\s+stats',
                r'stats\s+for\s+([A-Za-z\s\'-]+)',
                r'([A-Za-z\s\'-]+)\s+metrics',
                r'([A-Za-z\s\'-]+)\s+performance',
                r'([A-Za-z\s\'-]+)\s+data'
            ]
        }
        
        self.visualization_keywords = {
            'radar': ['radar', 'spider', 'comparison', 'profile', 'overview', 'comprehensive', 'multi-dimensional'],
            'bar': ['bar', 'chart', 'graph', 'ranking', 'top', 'best', 'worst', 'list', 'comparison'],
            'scatter': ['scatter', 'plot', 'correlation', 'relationship', 'distribution', 'scatterplot', 'correlate'],
            'heatmap': ['heatmap', 'heat', 'matrix', 'grid', 'intensity', 'density', 'pattern'],
            'line': ['line', 'trend', 'timeline', 'over time', 'progression', 'evolution', 'performance'],
            'pie': ['pie', 'distribution', 'percentage', 'share', 'proportion', 'breakdown', 'composition'],
            'network': ['network', 'connection', 'relationship', 'interaction', 'graph', 'web'],
            'formation': ['formation', 'tactics', 'positioning', 'setup', 'lineup', 'strategy'],
            'matrix': ['matrix', 'comparison', 'similarity', 'correlation', 'table', 'grid']
        }
        
        self.advanced_metrics_map = {
            'progressive_passes': ['progressive', 'forward', 'advancing', 'progressive pass'],
            'expected_goals': ['expected goals', 'xg', 'xG', 'expected goal'],
            'expected_assists': ['expected assists', 'xa', 'xA', 'expected assist'],
            'key_passes': ['key pass', 'key passes', 'chance creation'],
            'pressures': ['pressure', 'pressing', 'press'],
            'aerial_duels': ['aerial', 'air', 'heading', 'aerial duel'],
            'tackles': ['tackle', 'tackling', 'defensive'],
            'pass_accuracy': ['pass accuracy', 'passing accuracy', 'pass completion'],
            'possession': ['possession', 'ball control', 'retention'],
            'defensive_actions': ['defensive', 'defense', 'defending'],
            'through_balls': ['through ball', 'through balls', 'through pass'],
            'crosses': ['cross', 'crosses', 'crossing'],
            'dribbles': ['dribble', 'dribbling', 'take on'],
            'interceptions': ['interception', 'intercept', 'steal']
        }
        
        self.league_mapping = {
            'premier league': 'Premier League',
            'epl': 'Premier League',
            'english': 'Premier League',
            'la liga': 'La Liga',
            'spanish': 'La Liga',
            'bundesliga': 'Bundesliga',
            'german': 'Bundesliga',
            'serie a': 'Serie A',
            'italian': 'Serie A',
            'ligue 1': 'Ligue 1',
            'french': 'Ligue 1'
        }
        
        self.position_mapping = {
            'striker': 'FW',
            'forward': 'FW',
            'winger': 'FW',
            'attacker': 'FW',
            'midfielder': 'MF',
            'mid': 'MF',
            'defensive midfielder': 'MF',
            'attacking midfielder': 'MF',
            'central midfielder': 'MF',
            'defender': 'DF',
            'defence': 'DF',
            'defense': 'DF',
            'center back': 'DF',
            'centre back': 'DF',
            'full back': 'DF',
            'goalkeeper': 'GK',
            'keeper': 'GK',
            'gk': 'GK'
        }
    
    def parse_query(self, query: str) -> QueryIntent:
        """Parse a natural language query and extract comprehensive structured information."""
        try:
            query_lower = query.lower().strip()
            
            # Determine intent with confidence scoring
            intent, confidence = self._classify_intent(query_lower)
            
            # Extract entities with improved patterns
            entities = self._extract_entities(query)
            
            # Extract parameters with enhanced logic
            parameters = self._extract_parameters(query_lower)
            
            # Extract advanced metrics
            advanced_metrics = self._extract_advanced_metrics(query_lower)
            
            # Determine visualization type with context
            viz_type = self._determine_visualization_type(query_lower, intent, entities)
            
            # Extract filters
            filters = self._extract_filters(query_lower, entities)
            
            return QueryIntent(
                intent=intent,
                confidence=confidence,
                entities=entities,
                parameters=parameters,
                original_query=query,
                visualization_type=viz_type,
                advanced_metrics=advanced_metrics,
                filters=filters
            )
            
        except Exception as e:
            logger.error(f"Error parsing query: {e}")
            return QueryIntent(
                intent="unknown",
                confidence=0.0,
                entities={},
                parameters={},
                original_query=query,
                error=str(e)
            )
    
    def _classify_intent(self, query: str) -> Tuple[str, float]:
        """Classify the intent of the query with confidence scoring."""
        intent_scores = {}
        
        for intent, patterns in self.intent_patterns.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, query):
                    # Higher score for more specific patterns
                    if len(pattern.split()) > 2:
                        score += 0.3
                    else:
                        score += 0.2
            intent_scores[intent] = score
        
        if not intent_scores or max(intent_scores.values()) == 0:
            return "player_search", 0.5  # Default fallback
        
        best_intent = max(intent_scores, key=intent_scores.get)
        confidence = min(intent_scores[best_intent], 1.0)
        
        return best_intent, confidence
    
    def _extract_entities(self, query: str) -> Dict[str, Any]:
        """Extract named entities from the query with improved patterns."""
        entities = {}
        
        for entity_type, patterns in self.entity_patterns.items():
            for pattern in patterns:
                match = re.search(pattern, query, re.IGNORECASE)
                if match:
                    entity_value = match.group(1).strip()
                    # Clean up the entity value
                    entity_value = re.sub(r'\s+', ' ', entity_value)
                    entities[entity_type] = entity_value
                    break
        
        return entities
    
    def _extract_parameters(self, query: str) -> Dict[str, Any]:
        """Extract parameters from the query with enhanced logic."""
        parameters = {}
        
        # Extract numbers for limits
        numbers = re.findall(r'\b(\d+)\b', query)
        if numbers:
            # Use the first number as limit, but be smart about context
            if 'top' in query or 'best' in query or 'first' in query:
                parameters['limit'] = int(numbers[0])
            elif 'show' in query and len(numbers) == 1:
                parameters['limit'] = int(numbers[0])
            elif 'last' in query and len(numbers) == 1:
                parameters['limit'] = int(numbers[0])
        
        # Extract age ranges
        age_patterns = [
            r'age\s*(\d+)\s*to\s*(\d+)',
            r'between\s*(\d+)\s*and\s*(\d+)\s*years?',
            r'(\d+)\s*-\s*(\d+)\s*years?',
            r'from\s*(\d+)\s*to\s*(\d+)\s*years?'
        ]
        for pattern in age_patterns:
            match = re.search(pattern, query)
            if match:
                parameters['min_age'] = int(match.group(1))
                parameters['max_age'] = int(match.group(2))
                break
        
        # Extract specific ages
        age_match = re.search(r'age\s*(\d+)', query)
        if age_match:
            parameters['age'] = int(age_match.group(1))
        
        # Extract "under X" and "over X" age patterns
        under_match = re.search(r'under\s*(\d+)', query, re.IGNORECASE)
        if under_match:
            parameters['max_age'] = int(under_match.group(1)) - 1
        
        over_match = re.search(r'over\s*(\d+)', query, re.IGNORECASE)
        if over_match:
            parameters['min_age'] = int(over_match.group(1)) + 1
        
        # Extract "younger than" and "older than" patterns
        younger_match = re.search(r'younger\s+than\s*(\d+)', query, re.IGNORECASE)
        if younger_match:
            parameters['max_age'] = int(younger_match.group(1)) - 1
        
        older_match = re.search(r'older\s+than\s*(\d+)', query, re.IGNORECASE)
        if older_match:
            parameters['min_age'] = int(older_match.group(1)) + 1
        
        # Extract position with more comprehensive patterns
        position_patterns = [
            r'(striker|forward|attacker)',
            r'(midfielder|mid)',
            r'(defender|defence|defense)',
            r'(goalkeeper|keeper|gk)',
            r'(winger|wing)',
            r'(central|center)',
            r'(left|right)',
            r'(attacking|defensive)'
        ]
        for pattern in position_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                position = match.group(1).lower()
                # Map to standard position codes
                if position in self.position_mapping:
                    parameters['position'] = self.position_mapping[position]
                else:
                    parameters['position'] = position
                break
        
        # Extract league names
        for keyword, league in self.league_mapping.items():
            if keyword in query:
                parameters['league'] = league
                break
        
        # Extract team names (basic pattern)
        team_match = re.search(r'(arsenal|chelsea|liverpool|manchester|barcelona|real madrid|bayern|juventus|psg|man city|man united)', query, re.IGNORECASE)
        if team_match:
            parameters['team'] = team_match.group(1).lower()
        
        # Extract minimum values for stats
        min_patterns = [
            r'at least\s+(\d+)\s+(goals|assists|minutes)',
            r'minimum\s+(\d+)\s+(goals|assists|minutes)',
            r'over\s+(\d+)\s+(goals|assists|minutes)',
            r'more than\s+(\d+)\s+(goals|assists|minutes)',
            r'(\d+)\+\s+(goals|assists|minutes)'
        ]
        for pattern in min_patterns:
            match = re.search(pattern, query)
            if match:
                value = int(match.group(1))
                stat_type = match.group(2)
                if stat_type == 'goals':
                    parameters['min_goals'] = value
                elif stat_type == 'assists':
                    parameters['min_assists'] = value
                elif stat_type == 'minutes':
                    parameters['min_minutes'] = value
                break
        
        return parameters
    
    def _extract_advanced_metrics(self, query: str) -> List[str]:
        """Extract advanced metrics mentioned in the query."""
        metrics = []
        
        for metric, keywords in self.advanced_metrics_map.items():
            if any(keyword in query for keyword in keywords):
                metrics.append(metric)
        
        return metrics
    
    def _determine_visualization_type(self, query: str, intent: str, entities: Dict[str, Any]) -> Optional[str]:
        """Determine the appropriate visualization type based on query context."""
        # Check for explicit visualization keywords
        for viz_type, keywords in self.visualization_keywords.items():
            if any(keyword in query for keyword in keywords):
                return viz_type
        
        # Determine based on intent and context
        if intent == 'player_comparison':
            if len(entities.get('player_name', '').split()) > 1 or 'vs' in query:
                return 'radar'
            else:
                return 'bar'
        elif intent == 'player_search':
            if 'top' in query or 'best' in query:
                return 'bar'
            elif 'distribution' in query or 'breakdown' in query:
                return 'pie'
            else:
                return 'bar'
        elif intent == 'team_analysis':
            if 'formation' in query or 'tactics' in query:
                return 'formation'
            elif 'network' in query or 'connection' in query:
                return 'network'
            else:
                return 'bar'
        elif intent == 'advanced_metrics':
            if 'correlation' in query or 'relationship' in query:
                return 'scatter'
            elif 'heat' in query or 'intensity' in query:
                return 'heatmap'
            else:
                return 'bar'
        elif intent == 'statistical_analysis':
            return 'scatter'
        elif intent == 'performance_trends':
            return 'line'
        
        # Default fallback
        return 'bar'
    
    def _extract_filters(self, query: str, entities: Dict[str, Any]) -> Dict[str, Any]:
        """Extract filtering criteria from the query."""
        filters = {}
        
        # Extract minimum values
        min_patterns = [
            r'at least\s+(\d+)',
            r'minimum\s+(\d+)',
            r'over\s+(\d+)',
            r'more than\s+(\d+)'
        ]
        for pattern in min_patterns:
            match = re.search(pattern, query)
            if match:
                filters['min_value'] = int(match.group(1))
                break
        
        # Extract maximum values
        max_patterns = [
            r'at most\s+(\d+)',
            r'maximum\s+(\d+)',
            r'under\s+(\d+)',
            r'less than\s+(\d+)'
        ]
        for pattern in max_patterns:
            match = re.search(pattern, query)
            if match:
                filters['max_value'] = int(match.group(1))
                break
        
        # Extract time periods
        if 'this season' in query or 'current season' in query:
            filters['season'] = '2023-2024'
        elif 'last season' in query or 'previous season' in query:
            filters['season'] = '2022-2023'
        
        return filters
    
    def generate_structured_query(self, intent: QueryIntent) -> Dict[str, Any]:
        """Generate a structured query from the parsed intent."""
        structured_query = {
            'intent': intent.intent,
            'confidence': intent.confidence,
            'action': self._map_intent_to_action(intent.intent),
            'filters': intent.filters or {},
            'parameters': intent.parameters,
            'visualization': {
                'type': intent.visualization_type,
                'enabled': intent.visualization_type is not None
            },
            'advanced_metrics': intent.advanced_metrics or [],
            'entities': intent.entities
        }
        
        return structured_query
    
    def _map_intent_to_action(self, intent: str) -> str:
        """Map intent to API action."""
        intent_action_map = {
            'player_search': 'get_players',
            'player_comparison': 'compare_players',
            'team_analysis': 'get_teams',
            'league_analysis': 'get_leagues',
            'advanced_metrics': 'get_advanced_metrics',
            'visualization': 'create_visualization',
            'insights': 'generate_insights',
            'statistical_analysis': 'statistical_analysis',
            'performance_trends': 'get_performance_trends'
        }
        
        return intent_action_map.get(intent, 'get_players')
    
    def suggest_follow_up_questions(self, parsed_query: QueryIntent, results_count: int) -> List[str]:
        """Suggest follow-up questions based on the query and results."""
        intent = parsed_query.intent
        suggestions = []
        
        if intent == 'player_search':
            if results_count > 0:
                suggestions.extend([
                    "Create a radar chart comparison of these players",
                    "Show me their advanced metrics",
                    "Compare with players from other leagues",
                    "Generate insights about their performance"
                ])
            else:
                suggestions.extend([
                    "Try a different league",
                    "Remove some filters",
                    "Show me all players"
                ])
        
        elif intent == 'player_comparison':
            suggestions.extend([
                "Create a detailed radar chart",
                "Show me their team statistics",
                "Compare their performance over time",
                "Find similar players"
            ])
        
        elif intent == 'team_analysis':
            suggestions.extend([
                "Show me their best players",
                "Create a formation heatmap",
                "Compare with other teams",
                "Analyze their tactical approach"
            ])
        
        elif intent == 'advanced_metrics':
            suggestions.extend([
                "Create a correlation analysis",
                "Show me the heatmap of these metrics",
                "Find players with similar patterns",
                "Generate statistical insights"
            ])
        
        return suggestions[:3]  # Return top 3 suggestions

# Backward compatibility
QueryProcessor = AdvancedQueryProcessor
