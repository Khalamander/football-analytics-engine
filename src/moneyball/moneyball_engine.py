#!/usr/bin/env python3
"""
Moneyball Analytics Engine - Discover Undervalued Football Talent
Advanced analytics to find players who outperform their market value
"""
import numpy as np
import pandas as pd
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import json
import google.generativeai as genai
import os

class PlayerValueCategory(Enum):
    UNDERVALUED = "Undervalued"
    FAIRLY_VALUED = "Fairly Valued"
    OVERVALUED = "Overvalued"
    GOLDMINE = "Goldmine"
    BUST = "Bust"

@dataclass
class MoneyballAnalysis:
    player: Dict[str, Any]
    estimated_market_value: float
    performance_value: float
    value_ratio: float
    category: PlayerValueCategory
    key_metrics: Dict[str, float]
    comparison_players: List[Dict[str, Any]]
    investment_potential: float
    risk_score: float
    recommendation: str

@dataclass
class MarketInsight:
    trend: str
    description: str
    affected_players: List[str]
    market_impact: float
    opportunity_type: str

class MoneyballEngine:
    """Advanced analytics engine for discovering undervalued talent"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None
        
        # Position-specific value multipliers
        self.position_multipliers = {
            'FW': 1.4, 'ST': 1.5, 'CF': 1.4,
            'AM': 1.3, 'LW': 1.2, 'RW': 1.2,
            'MF': 1.0, 'CM': 1.0, 'DM': 0.9,
            'LB': 0.8, 'RB': 0.8, 'CB': 0.7,
            'GK': 0.6
        }
        
        # Age depreciation curve
        self.age_curve = {
            18: 0.3, 19: 0.4, 20: 0.5, 21: 0.6, 22: 0.7,
            23: 0.8, 24: 0.9, 25: 1.0, 26: 1.0, 27: 1.0,
            28: 0.95, 29: 0.9, 30: 0.8, 31: 0.7, 32: 0.6,
            33: 0.5, 34: 0.4, 35: 0.3, 36: 0.2, 37: 0.1
        }
        
        # League value multipliers
        self.league_multipliers = {
            'Premier League': 1.5,
            'La Liga': 1.3,
            'Bundesliga': 1.2,
            'Serie A': 1.1,
            'Ligue 1': 1.0,
            'Championship': 0.3,
            'Eredivisie': 0.4,
            'Primeira Liga': 0.4
        }
        
        # Performance metrics weights by position
        self.position_weights = {
            'FW': {'goals': 0.4, 'assists': 0.2, 'xG': 0.2, 'shots_on_target': 0.1, 'dribbles_completed': 0.1},
            'ST': {'goals': 0.5, 'assists': 0.15, 'xG': 0.2, 'shots_on_target': 0.1, 'aerial_duels_won': 0.05},
            'AM': {'assists': 0.3, 'key_passes': 0.25, 'xA': 0.2, 'goals': 0.15, 'progressive_passes': 0.1},
            'MF': {'assists': 0.25, 'key_passes': 0.2, 'pass_accuracy': 0.2, 'progressive_passes': 0.15, 'tackles': 0.1, 'goals': 0.1},
            'CM': {'pass_accuracy': 0.25, 'progressive_passes': 0.2, 'assists': 0.2, 'tackles': 0.15, 'key_passes': 0.1, 'goals': 0.1},
            'DM': {'tackles': 0.3, 'interceptions': 0.25, 'pass_accuracy': 0.2, 'duels_won': 0.15, 'progressive_passes': 0.1},
            'LB': {'tackles': 0.25, 'interceptions': 0.2, 'progressive_passes': 0.2, 'pass_accuracy': 0.15, 'duels_won': 0.1, 'assists': 0.1},
            'RB': {'tackles': 0.25, 'interceptions': 0.2, 'progressive_passes': 0.2, 'pass_accuracy': 0.15, 'duels_won': 0.1, 'assists': 0.1},
            'CB': {'tackles': 0.3, 'interceptions': 0.25, 'aerial_duels_won': 0.2, 'duels_won': 0.15, 'pass_accuracy': 0.1},
            'GK': {'saves': 0.4, 'clean_sheets': 0.3, 'pass_accuracy': 0.2, 'sweeper_clearances': 0.1}
        }

    def analyze_player_value(self, player: Dict[str, Any], market_data: Dict[str, Any] = None) -> MoneyballAnalysis:
        """Analyze a player's market value vs performance value"""
        
        # Estimate market value
        estimated_market_value = self._estimate_market_value(player)
        
        # Calculate performance value
        performance_value = self._calculate_performance_value(player)
        
        # Calculate value ratio
        value_ratio = performance_value / estimated_market_value if estimated_market_value > 0 else 0
        
        # Determine value category
        category = self._determine_value_category(value_ratio)
        
        # Calculate key metrics
        key_metrics = self._calculate_key_metrics(player)
        
        # Find comparison players
        comparison_players = self._find_comparison_players(player, market_data or {})
        
        # Calculate investment potential
        investment_potential = self._calculate_investment_potential(player, value_ratio, category)
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(player, category)
        
        # Generate recommendation
        recommendation = self._generate_recommendation(player, category, value_ratio, investment_potential, risk_score)
        
        return MoneyballAnalysis(
            player=player,
            estimated_market_value=estimated_market_value,
            performance_value=performance_value,
            value_ratio=value_ratio,
            category=category,
            key_metrics=key_metrics,
            comparison_players=comparison_players,
            investment_potential=investment_potential,
            risk_score=risk_score,
            recommendation=recommendation
        )

    def _estimate_market_value(self, player: Dict[str, Any]) -> float:
        """Estimate player's current market value"""
        
        # Base value from performance
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        age = player.get('age', 25)
        position = player.get('position', 'MF')
        league = player.get('league_name', 'Premier League')
        
        # Calculate base value
        base_value = goals * 3 + assists * 2
        
        # Apply position multiplier
        position_multiplier = self.position_multipliers.get(position, 1.0)
        
        # Apply age curve
        age_multiplier = self.age_curve.get(age, 0.8)
        
        # Apply league multiplier
        league_multiplier = self.league_multipliers.get(league, 1.0)
        
        # Calculate estimated value
        estimated_value = base_value * position_multiplier * age_multiplier * league_multiplier
        
        # Add some randomness to simulate market fluctuations
        market_noise = np.random.normal(1.0, 0.2)
        estimated_value *= market_noise
        
        # Cap between 1M and 150M
        return max(1.0, min(150.0, estimated_value))

    def _calculate_performance_value(self, player: Dict[str, Any]) -> float:
        """Calculate what the player's value should be based on performance"""
        
        position = player.get('position', 'MF')
        weights = self.position_weights.get(position, self.position_weights['MF'])
        
        # Calculate weighted performance score
        performance_score = 0
        total_weight = 0
        
        for metric, weight in weights.items():
            value = player.get(metric, 0)
            
            # Normalize metric value
            normalized_value = self._normalize_metric_value(metric, value)
            
            performance_score += normalized_value * weight
            total_weight += weight
        
        # Calculate performance value
        if total_weight > 0:
            avg_performance = performance_score / total_weight
        else:
            avg_performance = 0
        
        # Convert to monetary value
        performance_value = avg_performance * 50  # Scale factor
        
        # Apply league multiplier
        league = player.get('league_name', 'Premier League')
        league_multiplier = self.league_multipliers.get(league, 1.0)
        
        return performance_value * league_multiplier

    def _normalize_metric_value(self, metric: str, value: float) -> float:
        """Normalize metric values to 0-1 scale"""
        
        # Define normalization ranges for different metrics
        normalization_ranges = {
            'goals': 30,
            'assists': 20,
            'xG': 25,
            'xA': 15,
            'shots_on_target': 50,
            'dribbles_completed': 100,
            'key_passes': 80,
            'progressive_passes': 200,
            'pass_accuracy': 100,
            'tackles': 100,
            'interceptions': 80,
            'duels_won': 150,
            'aerial_duels_won': 100,
            'saves': 150,
            'clean_sheets': 20
        }
        
        max_value = normalization_ranges.get(metric, 50)
        return min(1.0, value / max_value)

    def _determine_value_category(self, value_ratio: float) -> PlayerValueCategory:
        """Determine player's value category"""
        
        if value_ratio >= 2.0:
            return PlayerValueCategory.GOLDMINE
        elif value_ratio >= 1.5:
            return PlayerValueCategory.UNDERVALUED
        elif value_ratio >= 0.8:
            return PlayerValueCategory.FAIRLY_VALUED
        elif value_ratio >= 0.5:
            return PlayerValueCategory.OVERVALUED
        else:
            return PlayerValueCategory.BUST

    def _calculate_key_metrics(self, player: Dict[str, Any]) -> Dict[str, float]:
        """Calculate key performance metrics"""
        
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        xg = player.get('xG', 0)
        xa = player.get('xA', 0)
        shots = player.get('shots', 0)
        shots_on_target = player.get('shots_on_target', 0)
        
        return {
            'goals_per_shot': goals / shots if shots > 0 else 0,
            'shots_on_target_rate': shots_on_target / shots if shots > 0 else 0,
            'xg_efficiency': goals / xg if xg > 0 else 0,
            'xa_efficiency': assists / xa if xa > 0 else 0,
            'total_contribution': goals + assists,
            'expected_contribution': xg + xa,
            'overperformance': (goals + assists) - (xg + xa)
        }

    def _find_comparison_players(self, player: Dict[str, Any], market_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Find players with similar market values for comparison"""
        
        # This would integrate with real market data
        # For now, return mock comparison players
        estimated_value = self._estimate_market_value(player)
        
        comparison_players = []
        
        # Find players within 20% of estimated value
        for other_player in market_data.get('players', []):
            other_value = self._estimate_market_value(other_player)
            if abs(other_value - estimated_value) / estimated_value <= 0.2:
                comparison_players.append(other_player)
        
        return comparison_players[:3]  # Top 3 comparisons

    def _calculate_investment_potential(self, player: Dict[str, Any], value_ratio: float, 
                                       category: PlayerValueCategory) -> float:
        """Calculate investment potential score"""
        
        base_potential = 0.5
        
        # Category multipliers
        category_multipliers = {
            PlayerValueCategory.GOLDMINE: 1.5,
            PlayerValueCategory.UNDERVALUED: 1.3,
            PlayerValueCategory.FAIRLY_VALUED: 1.0,
            PlayerValueCategory.OVERVALUED: 0.7,
            PlayerValueCategory.BUST: 0.3
        }
        
        category_multiplier = category_multipliers.get(category, 1.0)
        
        # Age bonus for young players
        age = player.get('age', 25)
        age_bonus = 0.2 if age < 23 else 0.1 if age < 26 else 0
        
        # Performance consistency bonus
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        performance_bonus = min(0.3, (goals + assists) * 0.01)
        
        return min(1.0, base_potential * category_multiplier + age_bonus + performance_bonus)

    def _calculate_risk_score(self, player: Dict[str, Any], category: PlayerValueCategory) -> float:
        """Calculate investment risk score (higher = more risky)"""
        
        base_risk = 0.3
        
        # Category risk multipliers
        category_risk_multipliers = {
            PlayerValueCategory.GOLDMINE: 0.5,  # Lower risk for goldmines
            PlayerValueCategory.UNDERVALUED: 0.7,
            PlayerValueCategory.FAIRLY_VALUED: 1.0,
            PlayerValueCategory.OVERVALUED: 1.3,
            PlayerValueCategory.BUST: 1.8
        }
        
        category_risk_multiplier = category_risk_multipliers.get(category, 1.0)
        
        # Age risk
        age = player.get('age', 25)
        age_risk = 0.2 if age > 30 else 0.1 if age > 28 else 0
        
        # Performance volatility risk
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        volatility_risk = 0.1 if (goals + assists) < 5 else 0
        
        return min(1.0, base_risk * category_risk_multiplier + age_risk + volatility_risk)

    def _generate_recommendation(self, player: Dict[str, Any], category: PlayerValueCategory, 
                                value_ratio: float, investment_potential: float, risk_score: float) -> str:
        """Generate investment recommendation"""
        
        if not self.model:
            return self._generate_fallback_recommendation(player, category, value_ratio)
        
        prompt = f"""
        Generate a professional investment recommendation for a football player.
        
        Player: {player.get('player_name', 'Unknown')}
        Team: {player.get('team_name', 'Unknown')}
        League: {player.get('league_name', 'Unknown')}
        Age: {player.get('age', 'Unknown')}
        Position: {player.get('position', 'Unknown')}
        
        Performance:
        - Goals: {player.get('goals', 0)}
        - Assists: {player.get('assists', 0)}
        - xG: {player.get('xG', 0)}
        - xA: {player.get('xA', 0)}
        
        Analysis:
        - Value Category: {category.value}
        - Value Ratio: {value_ratio:.2f}
        - Investment Potential: {investment_potential:.2f}
        - Risk Score: {risk_score:.2f}
        
        Requirements:
        1. Provide a clear BUY/HOLD/SELL recommendation
        2. Explain the reasoning based on data
        3. Include specific metrics
        4. Mention risks and opportunities
        5. Keep it professional and concise
        6. Under 200 words
        
        Generate the recommendation:
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return self._generate_fallback_recommendation(player, category, value_ratio)

    def _generate_fallback_recommendation(self, player: Dict[str, Any], category: PlayerValueCategory, 
                                        value_ratio: float) -> str:
        """Generate fallback recommendation when AI is not available"""
        
        name = player.get('player_name', 'Unknown Player')
        
        if category == PlayerValueCategory.GOLDMINE:
            return f"🔥 STRONG BUY: {name} is a GOLDMINE! Value ratio of {value_ratio:.2f} indicates massive undervaluation. This is a once-in-a-lifetime opportunity!"
        elif category == PlayerValueCategory.UNDERVALUED:
            return f"📈 BUY: {name} is undervalued with a {value_ratio:.2f} value ratio. Strong investment potential with moderate risk."
        elif category == PlayerValueCategory.FAIRLY_VALUED:
            return f"⚖️ HOLD: {name} is fairly valued at {value_ratio:.2f}. Monitor performance for future opportunities."
        elif category == PlayerValueCategory.OVERVALUED:
            return f"📉 SELL: {name} is overvalued at {value_ratio:.2f}. Consider selling before market correction."
        else:
            return f"❌ AVOID: {name} is a bust with {value_ratio:.2f} value ratio. High risk, low reward."

    def discover_undervalued_players(self, players: List[Dict[str, Any]], 
                                    min_value_ratio: float = 1.5) -> List[MoneyballAnalysis]:
        """Discover undervalued players in a dataset"""
        
        undervalued_players = []
        
        for player in players:
            analysis = self.analyze_player_value(player)
            
            if analysis.value_ratio >= min_value_ratio:
                undervalued_players.append(analysis)
        
        # Sort by value ratio (highest first)
        undervalued_players.sort(key=lambda x: x.value_ratio, reverse=True)
        
        return undervalued_players

    def generate_market_insights(self, players: List[Dict[str, Any]]) -> List[MarketInsight]:
        """Generate market insights and trends"""
        
        insights = []
        
        # Analyze position trends
        position_analysis = self._analyze_position_trends(players)
        if position_analysis:
            insights.append(position_analysis)
        
        # Analyze age trends
        age_analysis = self._analyze_age_trends(players)
        if age_analysis:
            insights.append(age_analysis)
        
        # Analyze league trends
        league_analysis = self._analyze_league_trends(players)
        if league_analysis:
            insights.append(league_analysis)
        
        return insights

    def _analyze_position_trends(self, players: List[Dict[str, Any]]) -> Optional[MarketInsight]:
        """Analyze position-specific market trends"""
        
        position_values = {}
        position_counts = {}
        
        for player in players:
            position = player.get('position', 'MF')
            value = self._estimate_market_value(player)
            
            if position not in position_values:
                position_values[position] = []
                position_counts[position] = 0
            
            position_values[position].append(value)
            position_counts[position] += 1
        
        # Find most undervalued position
        avg_values = {pos: np.mean(values) for pos, values in position_values.items()}
        
        if len(avg_values) > 1:
            min_position = min(avg_values, key=avg_values.get)
            max_position = max(avg_values, key=avg_values.get)
            
            return MarketInsight(
                trend=f"{min_position} players are undervalued",
                description=f"{min_position} players average {avg_values[min_position]:.1f}M vs {max_position} at {avg_values[max_position]:.1f}M",
                affected_players=[p['player_name'] for p in players if p.get('position') == min_position],
                market_impact=0.3,
                opportunity_type="Position Arbitrage"
            )
        
        return None

    def _analyze_age_trends(self, players: List[Dict[str, Any]]) -> Optional[MarketInsight]:
        """Analyze age-related market trends"""
        
        age_groups = {'Young (18-23)': [], 'Prime (24-28)': [], 'Veteran (29+)': []}
        
        for player in players:
            age = player.get('age', 25)
            value = self._estimate_market_value(player)
            
            if age <= 23:
                age_groups['Young (18-23)'].append(value)
            elif age <= 28:
                age_groups['Prime (24-28)'].append(value)
            else:
                age_groups['Veteran (29+)'].append(value)
        
        # Calculate average values
        avg_values = {group: np.mean(values) if values else 0 for group, values in age_groups.items()}
        
        # Find trend
        if avg_values['Young (18-23)'] > avg_values['Prime (24-28)']:
            return MarketInsight(
                trend="Young players are overvalued",
                description="Players under 23 average higher values than prime-age players",
                affected_players=[p['player_name'] for p in players if p.get('age', 25) <= 23],
                market_impact=0.4,
                opportunity_type="Age Arbitrage"
            )
        
        return None

    def _analyze_league_trends(self, players: List[Dict[str, Any]]) -> Optional[MarketInsight]:
        """Analyze league-specific market trends"""
        
        league_values = {}
        
        for player in players:
            league = player.get('league_name', 'Unknown')
            value = self._estimate_market_value(player)
            
            if league not in league_values:
                league_values[league] = []
            
            league_values[league].append(value)
        
        # Find undervalued league
        avg_values = {league: np.mean(values) for league, values in league_values.items()}
        
        if len(avg_values) > 1:
            min_league = min(avg_values, key=avg_values.get)
            max_league = max(avg_values, key=avg_values.get)
            
            return MarketInsight(
                trend=f"{min_league} players are undervalued",
                description=f"{min_league} players average {avg_values[min_league]:.1f}M vs {max_league} at {avg_values[max_league]:.1f}M",
                affected_players=[p['player_name'] for p in players if p.get('league_name') == min_league],
                market_impact=0.5,
                opportunity_type="League Arbitrage"
            )
        
        return None

    def create_investment_portfolio(self, players: List[Dict[str, Any]], 
                                  budget: float = 100.0) -> List[MoneyballAnalysis]:
        """Create an optimal investment portfolio"""
        
        # Analyze all players
        analyses = [self.analyze_player_value(player) for player in players]
        
        # Filter for good investments
        good_investments = [a for a in analyses if a.investment_potential > 0.6 and a.risk_score < 0.7]
        
        # Sort by investment potential
        good_investments.sort(key=lambda x: x.investment_potential, reverse=True)
        
        # Select portfolio
        portfolio = []
        remaining_budget = budget
        
        for analysis in good_investments:
            if remaining_budget >= analysis.estimated_market_value:
                portfolio.append(analysis)
                remaining_budget -= analysis.estimated_market_value
        
        return portfolio

# Example usage
if __name__ == "__main__":
    # Initialize Moneyball engine
    engine = MoneyballEngine()
    
    # Mock player data
    mock_player = {
        "player_name": "Bukayo Saka",
        "team_name": "Arsenal",
        "league_name": "Premier League",
        "position": "FW",
        "age": 22,
        "goals": 16,
        "assists": 9,
        "xG": 15.5,
        "xA": 8.2,
        "shots": 45,
        "shots_on_target": 28,
        "dribbles_completed": 35,
        "key_passes": 42,
        "progressive_passes": 89,
        "pass_accuracy": 82,
        "tackles": 12,
        "interceptions": 8,
        "duels_won": 67,
        "aerial_duels_won": 15
    }
    
    # Analyze player
    analysis = engine.analyze_player_value(mock_player)
    
    print(f"Player: {analysis.player['player_name']}")
    print(f"Estimated Market Value: {analysis.estimated_market_value:.1f}M")
    print(f"Performance Value: {analysis.performance_value:.1f}M")
    print(f"Value Ratio: {analysis.value_ratio:.2f}")
    print(f"Category: {analysis.category.value}")
    print(f"Investment Potential: {analysis.investment_potential:.2f}")
    print(f"Risk Score: {analysis.risk_score:.2f}")
    print(f"Recommendation: {analysis.recommendation}")
