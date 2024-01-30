#!/usr/bin/env python3
"""
Content Creation Engine - The Heart of the $100K Vision
Generates viral football content, blog posts, and social media posts
"""
import os
import json
import random
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import google.generativeai as genai

@dataclass
class ContentPiece:
    title: str
    content: str
    hashtags: List[str]
    platform: str
    engagement_score: float
    monetization_potential: float

class ContentCreationEngine:
    """Generates viral football content automatically"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None
        
        # Viral content templates
        self.viral_templates = {
            "hidden_gem": [
                "🔥 BREAKING: This {league} player is CRIMINALLY undervalued at {value}M",
                "💎 Hidden Gem Alert: {player} is outperforming {comparison_player} in EVERY metric",
                "⚡ This {position} is the BEST VALUE SIGNING of the season - here's why"
            ],
            "battle_royale": [
                "⚔️ BATTLE ROYALE: {player1} vs {player2} - Who's the REAL {theme}?",
                "🏆 ULTIMATE SHOWDOWN: {player1} vs {player2} - The stats will SHOCK you",
                "🔥 HEAD-TO-HEAD: {player1} vs {player2} - One will DOMINATE, one will FALL"
            ],
            "moneyball": [
                "📊 MONEYBALL ALERT: {player} costs {cost} but performs like a {comparison_value}M player",
                "💰 This {league} club found a {position} GOLDMINE for just {value}M",
                "🎯 STATS DON'T LIE: {player} is the most UNDERVALUED player in {league}"
            ],
            "prediction": [
                "🔮 CRYSTAL BALL: {player} will be worth {predicted_value}M by {timeframe}",
                "📈 PREDICTION: {team} will regret NOT signing {player} this summer",
                "⚡ BOLD PREDICTION: {player} will be the NEXT {comparison_player}"
            ]
        }
        
        # Engagement hooks
        self.engagement_hooks = [
            "The stats will SHOCK you",
            "You won't believe what I found",
            "This changes EVERYTHING",
            "The data doesn't lie",
            "This is INSANE",
            "Mind = BLOWN",
            "This is GAME-CHANGING"
        ]
        
        # Viral hashtags by category
        self.hashtag_sets = {
            "general": ["#FootballAnalytics", "#DataDriven", "#HiddenGems", "#FootballStats"],
            "premier_league": ["#PremierLeague", "#EPL", "#PL", "#EnglishFootball"],
            "la_liga": ["#LaLiga", "#SpanishFootball", "#ElClasico", "#RealMadrid", "#Barcelona"],
            "bundesliga": ["#Bundesliga", "#GermanFootball", "#BayernMunich", "#Dortmund"],
            "serie_a": ["#SerieA", "#ItalianFootball", "#Juventus", "#ACMilan", "#Inter"],
            "moneyball": ["#Moneyball", "#Undervalued", "#ValueSigning", "#Analytics"],
            "battle_royale": ["#BattleRoyale", "#HeadToHead", "#Comparison", "#Showdown"]
        }

    def generate_viral_content(self, data: Dict[str, Any], content_type: str = "auto") -> ContentPiece:
        """Generate viral content based on data insights"""
        
        if content_type == "auto":
            content_type = self._determine_best_content_type(data)
        
        if content_type == "hidden_gem":
            return self._generate_hidden_gem_content(data)
        elif content_type == "battle_royale":
            return self._generate_battle_royale_content(data)
        elif content_type == "moneyball":
            return self._generate_moneyball_content(data)
        elif content_type == "prediction":
            return self._generate_prediction_content(data)
        else:
            return self._generate_general_content(data)

    def _determine_best_content_type(self, data: Dict[str, Any]) -> str:
        """Determine the most viral content type based on data"""
        
        # Analyze data for viral potential
        players = data.get('players', [])
        if len(players) >= 2:
            return "battle_royale"
        
        player = players[0] if players else {}
        
        # Check for undervalued player indicators
        if self._is_undervalued(player):
            return "moneyball"
        
        # Check for hidden gem indicators
        if self._is_hidden_gem(player):
            return "hidden_gem"
        
        return "prediction"

    def _generate_hidden_gem_content(self, data: Dict[str, Any]) -> ContentPiece:
        """Generate hidden gem discovery content"""
        
        player = data.get('players', [{}])[0]
        league = data.get('league', 'Premier League')
        
        # Calculate undervaluation metrics
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        xg = player.get('xG', 0)
        xa = player.get('xA', 0)
        
        # Generate compelling narrative
        template = random.choice(self.viral_templates["hidden_gem"])
        
        # Mock market value (in real implementation, this would come from transfermarkt API)
        estimated_value = self._estimate_player_value(player)
        
        title = template.format(
            player=player.get('player_name', 'Unknown Player'),
            league=league,
            position=player.get('position', 'player'),
            value=estimated_value,
            comparison_player="top players"
        )
        
        # Generate detailed content
        content = self._generate_detailed_analysis(player, league, "hidden_gem")
        
        # Add engagement hook
        hook = random.choice(self.engagement_hooks)
        content = f"{hook}! {content}"
        
        # Generate hashtags
        hashtags = self._generate_hashtags(league, "hidden_gem")
        
        # Calculate engagement score
        engagement_score = self._calculate_engagement_score(player, "hidden_gem")
        
        # Calculate monetization potential
        monetization_potential = self._calculate_monetization_potential(player, league)
        
        return ContentPiece(
            title=title,
            content=content,
            hashtags=hashtags,
            platform="twitter",
            engagement_score=engagement_score,
            monetization_potential=monetization_potential
        )

    def _generate_battle_royale_content(self, data: Dict[str, Any]) -> ContentPiece:
        """Generate Battle Royale comparison content"""
        
        players = data.get('players', [])
        if len(players) < 2:
            return self._generate_general_content(data)
        
        player1, player2 = players[0], players[1]
        league = data.get('league', 'Premier League')
        
        # Determine battle theme
        theme = self._determine_battle_theme(player1, player2)
        
        template = random.choice(self.viral_templates["battle_royale"])
        
        title = template.format(
            player1=player1.get('player_name', 'Player 1'),
            player2=player2.get('player_name', 'Player 2'),
            theme=theme
        )
        
        # Generate detailed comparison
        content = self._generate_battle_analysis(player1, player2, theme)
        
        # Add engagement hook
        hook = random.choice(self.engagement_hooks)
        content = f"{hook}! {content}"
        
        # Generate hashtags
        hashtags = self._generate_hashtags(league, "battle_royale")
        
        # Calculate engagement score
        engagement_score = self._calculate_engagement_score([player1, player2], "battle_royale")
        
        # Calculate monetization potential
        monetization_potential = self._calculate_monetization_potential([player1, player2], league)
        
        return ContentPiece(
            title=title,
            content=content,
            hashtags=hashtags,
            platform="twitter",
            engagement_score=engagement_score,
            monetization_potential=monetization_potential
        )

    def _generate_moneyball_content(self, data: Dict[str, Any]) -> ContentPiece:
        """Generate Moneyball-style undervalued player content"""
        
        player = data.get('players', [{}])[0]
        league = data.get('league', 'Premier League')
        
        template = random.choice(self.viral_templates["moneyball"])
        
        # Calculate value metrics
        estimated_value = self._estimate_player_value(player)
        performance_value = self._calculate_performance_value(player)
        
        title = template.format(
            player=player.get('player_name', 'Unknown Player'),
            league=league,
            position=player.get('position', 'player'),
            cost=estimated_value,
            comparison_value=performance_value,
            value=estimated_value
        )
        
        # Generate detailed analysis
        content = self._generate_moneyball_analysis(player, league)
        
        # Add engagement hook
        hook = random.choice(self.engagement_hooks)
        content = f"{hook}! {content}"
        
        # Generate hashtags
        hashtags = self._generate_hashtags(league, "moneyball")
        
        # Calculate engagement score
        engagement_score = self._calculate_engagement_score(player, "moneyball")
        
        # Calculate monetization potential
        monetization_potential = self._calculate_monetization_potential(player, league)
        
        return ContentPiece(
            title=title,
            content=content,
            hashtags=hashtags,
            platform="twitter",
            engagement_score=engagement_score,
            monetization_potential=monetization_potential
        )

    def _generate_prediction_content(self, data: Dict[str, Any]) -> ContentPiece:
        """Generate prediction-based content"""
        
        player = data.get('players', [{}])[0]
        league = data.get('league', 'Premier League')
        
        template = random.choice(self.viral_templates["prediction"])
        
        # Generate predictions
        predicted_value = self._predict_future_value(player)
        timeframe = "next season"
        comparison_player = self._find_comparison_player(player)
        
        title = template.format(
            player=player.get('player_name', 'Unknown Player'),
            team=player.get('team_name', 'Unknown Team'),
            predicted_value=predicted_value,
            timeframe=timeframe,
            comparison_player=comparison_player
        )
        
        # Generate detailed prediction
        content = self._generate_prediction_analysis(player, league)
        
        # Add engagement hook
        hook = random.choice(self.engagement_hooks)
        content = f"{hook}! {content}"
        
        # Generate hashtags
        hashtags = self._generate_hashtags(league, "prediction")
        
        # Calculate engagement score
        engagement_score = self._calculate_engagement_score(player, "prediction")
        
        # Calculate monetization potential
        monetization_potential = self._calculate_monetization_potential(player, league)
        
        return ContentPiece(
            title=title,
            content=content,
            hashtags=hashtags,
            platform="twitter",
            engagement_score=engagement_score,
            monetization_potential=monetization_potential
        )

    def _generate_detailed_analysis(self, player: Dict[str, Any], league: str, content_type: str) -> str:
        """Generate detailed analysis using AI"""
        
        if not self.model:
            return self._generate_fallback_analysis(player, league, content_type)
        
        prompt = f"""
        Generate a compelling, data-driven analysis for a football player that will go viral on social media.
        
        Player: {player.get('player_name', 'Unknown')}
        Team: {player.get('team_name', 'Unknown')}
        League: {league}
        Position: {player.get('position', 'Unknown')}
        Age: {player.get('age', 'Unknown')}
        
        Key Stats:
        - Goals: {player.get('goals', 0)}
        - Assists: {player.get('assists', 0)}
        - xG: {player.get('xG', 0)}
        - xA: {player.get('xA', 0)}
        - Pass Accuracy: {player.get('pass_accuracy', 0)}%
        - Tackles: {player.get('tackles', 0)}
        
        Content Type: {content_type}
        
        Requirements:
        1. Start with a shocking statistic or comparison
        2. Use data to tell a compelling story
        3. Include specific numbers and percentages
        4. End with a bold prediction or conclusion
        5. Keep it under 280 characters for Twitter
        6. Use emojis strategically
        7. Make it shareable and engaging
        
        Generate the analysis:
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return self._generate_fallback_analysis(player, league, content_type)

    def _generate_battle_analysis(self, player1: Dict[str, Any], player2: Dict[str, Any], theme: str) -> str:
        """Generate Battle Royale analysis"""
        
        if not self.model:
            return self._generate_fallback_battle_analysis(player1, player2, theme)
        
        prompt = f"""
        Generate a thrilling head-to-head comparison between two football players that will create engagement.
        
        Player 1: {player1.get('player_name', 'Unknown')} ({player1.get('team_name', 'Unknown')})
        Player 2: {player2.get('player_name', 'Unknown')} ({player2.get('team_name', 'Unknown')})
        
        Theme: {theme}
        
        Player 1 Stats:
        - Goals: {player1.get('goals', 0)}
        - Assists: {player1.get('assists', 0)}
        - xG: {player1.get('xG', 0)}
        - xA: {player1.get('xA', 0)}
        
        Player 2 Stats:
        - Goals: {player2.get('goals', 0)}
        - Assists: {player2.get('assists', 0)}
        - xG: {player2.get('xG', 0)}
        - xA: {player2.get('xA', 0)}
        
        Requirements:
        1. Create a dramatic narrative
        2. Use specific statistics to make your case
        3. Build tension and excitement
        4. End with a clear winner or cliffhanger
        5. Keep it under 280 characters
        6. Use emojis and dramatic language
        
        Generate the battle analysis:
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return self._generate_fallback_battle_analysis(player1, player2, theme)

    def _generate_moneyball_analysis(self, player: Dict[str, Any], league: str) -> str:
        """Generate Moneyball-style analysis"""
        
        if not self.model:
            return self._generate_fallback_moneyball_analysis(player, league)
        
        prompt = f"""
        Generate a Moneyball-style analysis showing why this player is undervalued.
        
        Player: {player.get('player_name', 'Unknown')}
        Team: {player.get('team_name', 'Unknown')}
        League: {league}
        
        Stats:
        - Goals: {player.get('goals', 0)}
        - Assists: {player.get('assists', 0)}
        - xG: {player.get('xG', 0)}
        - xA: {player.get('xA', 0)}
        - Pass Accuracy: {player.get('pass_accuracy', 0)}%
        
        Requirements:
        1. Focus on value and efficiency
        2. Compare to overvalued players
        3. Use advanced metrics
        4. Make a case for why clubs should sign them
        5. Keep it under 280 characters
        6. Use financial/analytical language
        
        Generate the Moneyball analysis:
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return self._generate_fallback_moneyball_analysis(player, league)

    def _generate_prediction_analysis(self, player: Dict[str, Any], league: str) -> str:
        """Generate prediction-based analysis"""
        
        if not self.model:
            return self._generate_fallback_prediction_analysis(player, league)
        
        prompt = f"""
        Generate a bold prediction about this football player's future.
        
        Player: {player.get('player_name', 'Unknown')}
        Team: {player.get('team_name', 'Unknown')}
        League: {league}
        Age: {player.get('age', 'Unknown')}
        
        Current Stats:
        - Goals: {player.get('goals', 0)}
        - Assists: {player.get('assists', 0)}
        - xG: {player.get('xG', 0)}
        - xA: {player.get('xA', 0)}
        
        Requirements:
        1. Make a specific, bold prediction
        2. Use data to support your prediction
        3. Include a timeframe
        4. Make it memorable and shareable
        5. Keep it under 280 characters
        6. Use confident, predictive language
        
        Generate the prediction:
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return self._generate_fallback_prediction_analysis(player, league)

    def _generate_fallback_analysis(self, player: Dict[str, Any], league: str, content_type: str) -> str:
        """Fallback analysis when AI is not available"""
        
        name = player.get('player_name', 'Unknown Player')
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        xg = player.get('xG', 0)
        
        if content_type == "hidden_gem":
            return f"🔥 {name} is CRIMINALLY undervalued! {goals} goals, {assists} assists, {xg} xG - this {league} talent is flying under the radar! 💎"
        elif content_type == "moneyball":
            return f"💰 {name} is the BEST VALUE signing in {league}! {goals} goals for pennies - clubs are sleeping on this gem! 📊"
        else:
            return f"⚡ {name} is DOMINATING {league}! {goals} goals, {assists} assists - this player is UNSTOPPABLE! 🚀"

    def _generate_fallback_battle_analysis(self, player1: Dict[str, Any], player2: Dict[str, Any], theme: str) -> str:
        """Fallback battle analysis"""
        
        name1 = player1.get('player_name', 'Player 1')
        name2 = player2.get('player_name', 'Player 2')
        goals1 = player1.get('goals', 0)
        goals2 = player2.get('goals', 0)
        
        if goals1 > goals2:
            winner = name1
        elif goals2 > goals1:
            winner = name2
        else:
            winner = "It's a TIE"
        
        return f"⚔️ {name1} vs {name2} - {theme} BATTLE! {winner} takes the crown! 👑 The stats don't lie! 📊"

    def _generate_fallback_moneyball_analysis(self, player: Dict[str, Any], league: str) -> str:
        """Fallback Moneyball analysis"""
        
        name = player.get('player_name', 'Unknown Player')
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        
        return f"📊 {name} is the ULTIMATE Moneyball signing! {goals} goals, {assists} assists in {league} - clubs are missing a GOLDMINE! 💰"

    def _generate_fallback_prediction_analysis(self, player: Dict[str, Any], league: str) -> str:
        """Fallback prediction analysis"""
        
        name = player.get('player_name', 'Unknown Player')
        age = player.get('age', 'Unknown')
        
        return f"🔮 {name} ({age} years old) will be the NEXT BIG THING in {league}! Mark my words - this prediction will AGE LIKE WINE! 🍷"

    def _determine_battle_theme(self, player1: Dict[str, Any], player2: Dict[str, Any]) -> str:
        """Determine the theme for a battle royale"""
        
        pos1 = player1.get('position', '')
        pos2 = player2.get('position', '')
        
        if pos1 == pos2:
            if pos1 in ['FW', 'ST']:
                return "GOALSCORER"
            elif pos1 in ['MF', 'CM', 'AM']:
                return "PLAYMAKER"
            elif pos1 in ['DF', 'CB', 'LB', 'RB']:
                return "DEFENDER"
            else:
                return "PLAYER"
        else:
            return "ALL-ROUNDER"

    def _is_undervalued(self, player: Dict[str, Any]) -> bool:
        """Check if player shows undervalued indicators"""
        
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        xg = player.get('xG', 0)
        xa = player.get('xA', 0)
        
        # Simple undervaluation logic
        total_contribution = goals + assists
        expected_contribution = xg + xa
        
        return total_contribution > expected_contribution * 1.2

    def _is_hidden_gem(self, player: Dict[str, Any]) -> bool:
        """Check if player is a hidden gem"""
        
        age = player.get('age', 25)
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        
        # Young player with good stats
        return age < 25 and (goals > 5 or assists > 5)

    def _estimate_player_value(self, player: Dict[str, Any]) -> int:
        """Estimate player market value (mock implementation)"""
        
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        age = player.get('age', 25)
        position = player.get('position', 'MF')
        
        # Simple value calculation
        base_value = goals * 2 + assists * 1.5
        
        # Age multiplier
        if age < 22:
            age_multiplier = 1.5
        elif age < 25:
            age_multiplier = 1.2
        elif age < 28:
            age_multiplier = 1.0
        else:
            age_multiplier = 0.8
        
        # Position multiplier
        position_multipliers = {
            'FW': 1.3,
            'ST': 1.4,
            'AM': 1.2,
            'MF': 1.0,
            'CM': 1.0,
            'DF': 0.8,
            'CB': 0.7,
            'LB': 0.9,
            'RB': 0.9,
            'GK': 0.6
        }
        
        position_multiplier = position_multipliers.get(position, 1.0)
        
        estimated_value = int(base_value * age_multiplier * position_multiplier)
        
        # Cap between 1M and 100M
        return max(1, min(100, estimated_value))

    def _calculate_performance_value(self, player: Dict[str, Any]) -> int:
        """Calculate what the player's value should be based on performance"""
        
        return int(self._estimate_player_value(player) * 1.5)  # 50% undervalued

    def _predict_future_value(self, player: Dict[str, Any]) -> int:
        """Predict future market value"""
        
        current_value = self._estimate_player_value(player)
        age = player.get('age', 25)
        
        # Predict value in 2 years
        if age < 23:
            return int(current_value * 2.0)  # Young players double in value
        elif age < 26:
            return int(current_value * 1.5)  # Prime players increase 50%
        else:
            return int(current_value * 0.8)  # Older players decrease

    def _find_comparison_player(self, player: Dict[str, Any]) -> str:
        """Find a comparison player"""
        
        position = player.get('position', 'MF')
        
        comparisons = {
            'FW': 'Haaland',
            'ST': 'Kane',
            'AM': 'De Bruyne',
            'MF': 'Modrić',
            'CM': 'Kroos',
            'DF': 'Van Dijk',
            'CB': 'Ramos',
            'LB': 'Robertson',
            'RB': 'Trent',
            'GK': 'Alisson'
        }
        
        return comparisons.get(position, 'Messi')

    def _generate_hashtags(self, league: str, content_type: str) -> List[str]:
        """Generate relevant hashtags"""
        
        hashtags = []
        
        # Add league-specific hashtags
        league_lower = league.lower()
        if 'premier' in league_lower:
            hashtags.extend(self.hashtag_sets['premier_league'])
        elif 'liga' in league_lower:
            hashtags.extend(self.hashtag_sets['la_liga'])
        elif 'bundesliga' in league_lower:
            hashtags.extend(self.hashtag_sets['bundesliga'])
        elif 'serie' in league_lower:
            hashtags.extend(self.hashtag_sets['serie_a'])
        
        # Add content-type specific hashtags
        if content_type == "moneyball":
            hashtags.extend(self.hashtag_sets['moneyball'])
        elif content_type == "battle_royale":
            hashtags.extend(self.hashtag_sets['battle_royale'])
        
        # Add general hashtags
        hashtags.extend(self.hashtag_sets['general'])
        
        # Limit to 5 hashtags
        return hashtags[:5]

    def _calculate_engagement_score(self, player_data: Any, content_type: str) -> float:
        """Calculate potential engagement score"""
        
        base_score = 0.5
        
        # Content type multipliers
        type_multipliers = {
            "battle_royale": 1.5,
            "moneyball": 1.3,
            "hidden_gem": 1.2,
            "prediction": 1.1
        }
        
        multiplier = type_multipliers.get(content_type, 1.0)
        
        # Player performance bonus
        if isinstance(player_data, list):
            # Battle royale
            total_goals = sum(p.get('goals', 0) for p in player_data)
            total_assists = sum(p.get('assists', 0) for p in player_data)
        else:
            # Single player
            total_goals = player_data.get('goals', 0)
            total_assists = player_data.get('assists', 0)
        
        performance_bonus = min(0.3, (total_goals + total_assists) * 0.02)
        
        return min(1.0, base_score * multiplier + performance_bonus)

    def _calculate_monetization_potential(self, player_data: Any, league: str) -> float:
        """Calculate monetization potential"""
        
        base_potential = 0.3
        
        # League multipliers
        league_multipliers = {
            "Premier League": 1.5,
            "La Liga": 1.2,
            "Bundesliga": 1.1,
            "Serie A": 1.0,
            "Ligue 1": 0.9
        }
        
        league_multiplier = league_multipliers.get(league, 1.0)
        
        # Player value bonus
        if isinstance(player_data, list):
            avg_value = sum(self._estimate_player_value(p) for p in player_data) / len(player_data)
        else:
            avg_value = self._estimate_player_value(player_data)
        
        value_bonus = min(0.4, avg_value * 0.01)
        
        return min(1.0, base_potential * league_multiplier + value_bonus)

    def generate_content_batch(self, queries: List[str], content_types: List[str] = None) -> List[ContentPiece]:
        """Generate multiple content pieces"""
        
        if content_types is None:
            content_types = ["auto"] * len(queries)
        
        content_pieces = []
        
        for query, content_type in zip(queries, content_types):
            try:
                # This would integrate with the AI engine to get data
                # For now, we'll create mock data
                mock_data = self._create_mock_data_for_query(query)
                
                content_piece = self.generate_viral_content(mock_data, content_type)
                content_pieces.append(content_piece)
                
            except Exception as e:
                print(f"Error generating content for '{query}': {e}")
        
        return content_pieces

    def _create_mock_data_for_query(self, query: str) -> Dict[str, Any]:
        """Create mock data for testing (replace with real AI integration)"""
        
        # This would be replaced with actual AI engine integration
        return {
            "players": [
                {
                    "player_name": "Mock Player",
                    "team_name": "Mock Team",
                    "league": "Premier League",
                    "position": "FW",
                    "age": 24,
                    "goals": 15,
                    "assists": 8,
                    "xG": 12.5,
                    "xA": 6.2
                }
            ],
            "league": "Premier League"
        }

    def export_content(self, content_pieces: List[ContentPiece], format: str = "json") -> str:
        """Export content pieces"""
        
        if format == "json":
            return json.dumps([{
                "title": piece.title,
                "content": piece.content,
                "hashtags": piece.hashtags,
                "platform": piece.platform,
                "engagement_score": piece.engagement_score,
                "monetization_potential": piece.monetization_potential,
                "timestamp": datetime.now().isoformat()
            } for piece in content_pieces], indent=2)
        
        elif format == "csv":
            import csv
            import io
            
            output = io.StringIO()
            writer = csv.writer(output)
            
            writer.writerow(["Title", "Content", "Hashtags", "Platform", "Engagement Score", "Monetization Potential"])
            
            for piece in content_pieces:
                writer.writerow([
                    piece.title,
                    piece.content,
                    " ".join(piece.hashtags),
                    piece.platform,
                    piece.engagement_score,
                    piece.monetization_potential
                ])
            
            return output.getvalue()
        
        else:
            return "\n\n".join([
                f"Title: {piece.title}\nContent: {piece.content}\nHashtags: {' '.join(piece.hashtags)}"
                for piece in content_pieces
            ])

# Example usage
if __name__ == "__main__":
    # Initialize content creation engine
    engine = ContentCreationEngine()
    
    # Generate viral content
    mock_data = {
        "players": [
            {
                "player_name": "Bukayo Saka",
                "team_name": "Arsenal",
                "league": "Premier League",
                "position": "FW",
                "age": 22,
                "goals": 16,
                "assists": 9,
                "xG": 15.5,
                "xA": 8.2
            }
        ],
        "league": "Premier League"
    }
    
    content = engine.generate_viral_content(mock_data, "hidden_gem")
    print(f"Title: {content.title}")
    print(f"Content: {content.content}")
    print(f"Hashtags: {' '.join(content.hashtags)}")
    print(f"Engagement Score: {content.engagement_score}")
    print(f"Monetization Potential: {content.monetization_potential}")
