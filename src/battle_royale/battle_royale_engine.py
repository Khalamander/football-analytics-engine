#!/usr/bin/env python3
"""
Battle Royale Engine - The Ultimate Football Showdown System
Creates themed competitions and generates viral matchup content
"""
import random
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum
import google.generativeai as genai
import os

class BattleTheme(Enum):
    ONE_MAN_ARMY = "One-Man Army"
    MASTER_OF_CHAOS = "Master of Chaos"
    SILENT_ASSASSIN = "Silent Assassin"
    IRON_WALL = "Iron Wall"
    CREATIVE_GENIUS = "Creative Genius"
    SPEED_DEMON = "Speed Demon"
    CLUTCH_KING = "Clutch King"
    YOUNG_GUN = "Young Gun"
    VETERAN_WARRIOR = "Veteran Warrior"
    BREAKOUT_STAR = "Breakout Star"

@dataclass
class BattleRoyale:
    theme: BattleTheme
    players: List[Dict[str, Any]]
    winner: Optional[Dict[str, Any]]
    battle_stats: Dict[str, Any]
    narrative: str
    viral_potential: float

@dataclass
class BattleResult:
    winner: Dict[str, Any]
    loser: Dict[str, Any]
    score_difference: float
    key_metrics: Dict[str, Any]
    narrative: str
    viral_hooks: List[str]

class BattleRoyaleEngine:
    """Creates and manages Battle Royale competitions"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None
        
        # Battle themes and their criteria
        self.theme_criteria = {
            BattleTheme.ONE_MAN_ARMY: {
                "description": "Players who carry their team single-handedly",
                "metrics": ["goals", "assists", "xG", "xA"],
                "weights": [0.4, 0.3, 0.2, 0.1],
                "min_threshold": {"goals": 10, "assists": 5}
            },
            BattleTheme.MASTER_OF_CHAOS: {
                "description": "Players who create chaos and unpredictability",
                "metrics": ["dribbles_completed", "key_passes", "progressive_passes"],
                "weights": [0.4, 0.3, 0.3],
                "min_threshold": {"dribbles_completed": 20, "key_passes": 15}
            },
            BattleTheme.SILENT_ASSASSIN: {
                "description": "Underrated players with high efficiency",
                "metrics": ["goals_per_shot", "pass_accuracy", "xG", "xA"],
                "weights": [0.3, 0.2, 0.3, 0.2],
                "min_threshold": {"goals": 5, "pass_accuracy": 85}
            },
            BattleTheme.IRON_WALL: {
                "description": "Defensive stalwarts who never break",
                "metrics": ["tackles", "interceptions", "duels_won", "aerial_duels_won"],
                "weights": [0.3, 0.3, 0.2, 0.2],
                "min_threshold": {"tackles": 30, "interceptions": 20}
            },
            BattleTheme.CREATIVE_GENIUS: {
                "description": "Players with exceptional creativity and vision",
                "metrics": ["assists", "key_passes", "xA", "progressive_passes"],
                "weights": [0.3, 0.3, 0.2, 0.2],
                "min_threshold": {"assists": 8, "key_passes": 20}
            },
            BattleTheme.SPEED_DEMON: {
                "description": "Players who rely on pace and acceleration",
                "metrics": ["dribbles_completed", "progressive_passes", "goals"],
                "weights": [0.4, 0.3, 0.3],
                "min_threshold": {"dribbles_completed": 25, "goals": 5}
            },
            BattleTheme.CLUTCH_KING: {
                "description": "Players who perform in crucial moments",
                "metrics": ["goals", "assists", "xG", "xA"],
                "weights": [0.4, 0.3, 0.2, 0.1],
                "min_threshold": {"goals": 8, "assists": 5}
            },
            BattleTheme.YOUNG_GUN: {
                "description": "Rising stars under 23",
                "metrics": ["goals", "assists", "age"],
                "weights": [0.4, 0.4, -0.2],  # Negative weight for age (younger is better)
                "min_threshold": {"age": 23, "goals": 3}
            },
            BattleTheme.VETERAN_WARRIOR: {
                "description": "Experienced players over 30",
                "metrics": ["goals", "assists", "age"],
                "weights": [0.3, 0.3, 0.4],  # Positive weight for age (older is better)
                "min_threshold": {"age": 30, "goals": 2}
            },
            BattleTheme.BREAKOUT_STAR: {
                "description": "Players having their breakthrough season",
                "metrics": ["goals", "assists", "xG", "xA"],
                "weights": [0.3, 0.3, 0.2, 0.2],
                "min_threshold": {"goals": 6, "assists": 4}
            }
        }
        
        # Battle narratives and hooks
        self.battle_narratives = {
            BattleTheme.ONE_MAN_ARMY: [
                "The ultimate solo warrior",
                "One player, one mission",
                "The lone wolf dominates",
                "Single-handedly carrying the team"
            ],
            BattleTheme.MASTER_OF_CHAOS: [
                "Chaos is their middle name",
                "Creating mayhem on the pitch",
                "The unpredictable force",
                "Chaos theory in action"
            ],
            BattleTheme.SILENT_ASSASSIN: [
                "Silent but deadly",
                "The quiet destroyer",
                "Under the radar, over the top",
                "Stealth mode activated"
            ],
            BattleTheme.IRON_WALL: [
                "The immovable object",
                "Defense is an art",
                "The wall that never breaks",
                "Iron will, iron defense"
            ],
            BattleTheme.CREATIVE_GENIUS: [
                "The artist of the pitch",
                "Creativity unleashed",
                "Vision beyond imagination",
                "The master craftsman"
            ],
            BattleTheme.SPEED_DEMON: [
                "Speed kills",
                "The lightning bolt",
                "Faster than light",
                "Speed is their weapon"
            ],
            BattleTheme.CLUTCH_KING: [
                "When it matters most",
                "The pressure cooker",
                "Big game player",
                "Clutch gene activated"
            ],
            BattleTheme.YOUNG_GUN: [
                "The future is now",
                "Youth vs experience",
                "The rising star",
                "Next generation leader"
            ],
            BattleTheme.VETERAN_WARRIOR: [
                "Experience speaks volumes",
                "The wise warrior",
                "Age is just a number",
                "Veteran's wisdom"
            ],
            BattleTheme.BREAKOUT_STAR: [
                "The breakthrough moment",
                "From zero to hero",
                "The revelation",
                "Breaking through barriers"
            ]
        }

    def create_battle_royale(self, theme: BattleTheme, players: List[Dict[str, Any]], 
                           league: str = "Premier League") -> BattleRoyale:
        """Create a Battle Royale competition"""
        
        # Filter players based on theme criteria
        eligible_players = self._filter_players_by_theme(players, theme)
        
        if len(eligible_players) < 2:
            raise ValueError(f"Not enough eligible players for theme: {theme.value}")
        
        # Select top 2 players for the battle
        battle_players = self._select_battle_players(eligible_players, theme)
        
        # Calculate battle stats
        battle_stats = self._calculate_battle_stats(battle_players, theme)
        
        # Determine winner
        winner = self._determine_winner(battle_players, theme, battle_stats)
        
        # Generate narrative
        narrative = self._generate_battle_narrative(battle_players, winner, theme, battle_stats)
        
        # Calculate viral potential
        viral_potential = self._calculate_viral_potential(battle_players, theme, battle_stats)
        
        return BattleRoyale(
            theme=theme,
            players=battle_players,
            winner=winner,
            battle_stats=battle_stats,
            narrative=narrative,
            viral_potential=viral_potential
        )

    def _filter_players_by_theme(self, players: List[Dict[str, Any]], theme: BattleTheme) -> List[Dict[str, Any]]:
        """Filter players based on theme criteria"""
        
        criteria = self.theme_criteria[theme]
        eligible_players = []
        
        for player in players:
            # Check minimum thresholds
            meets_threshold = True
            for metric, threshold in criteria["min_threshold"].items():
                if metric == "age":
                    if theme == BattleTheme.YOUNG_GUN:
                        if player.get(metric, 25) > threshold:
                            meets_threshold = False
                    elif theme == BattleTheme.VETERAN_WARRIOR:
                        if player.get(metric, 25) < threshold:
                            meets_threshold = False
                else:
                    if player.get(metric, 0) < threshold:
                        meets_threshold = False
            
            if meets_threshold:
                eligible_players.append(player)
        
        return eligible_players

    def _select_battle_players(self, eligible_players: List[Dict[str, Any]], theme: BattleTheme) -> List[Dict[str, Any]]:
        """Select the top 2 players for battle"""
        
        criteria = self.theme_criteria[theme]
        
        # Calculate theme scores for all eligible players
        player_scores = []
        for player in eligible_players:
            score = self._calculate_theme_score(player, theme)
            player_scores.append((player, score))
        
        # Sort by score and select top 2
        player_scores.sort(key=lambda x: x[1], reverse=True)
        
        return [player for player, score in player_scores[:2]]

    def _calculate_theme_score(self, player: Dict[str, Any], theme: BattleTheme) -> float:
        """Calculate player's score for a specific theme"""
        
        criteria = self.theme_criteria[theme]
        metrics = criteria["metrics"]
        weights = criteria["weights"]
        
        total_score = 0
        total_weight = 0
        
        for metric, weight in zip(metrics, weights):
            value = player.get(metric, 0)
            
            # Normalize the value
            if metric == "age":
                if theme == BattleTheme.YOUNG_GUN:
                    # Younger is better
                    normalized_value = max(0, 25 - value) / 25
                elif theme == BattleTheme.VETERAN_WARRIOR:
                    # Older is better
                    normalized_value = min(1, (value - 30) / 10)
                else:
                    normalized_value = 0.5
            else:
                # Higher is better for most metrics
                normalized_value = min(1, value / 50)  # Cap at 50 for normalization
            
            total_score += normalized_value * weight
            total_weight += abs(weight)
        
        return total_score / total_weight if total_weight > 0 else 0

    def _calculate_battle_stats(self, players: List[Dict[str, Any]], theme: BattleTheme) -> Dict[str, Any]:
        """Calculate comprehensive battle statistics"""
        
        criteria = self.theme_criteria[theme]
        metrics = criteria["metrics"]
        
        battle_stats = {
            "theme": theme.value,
            "player_scores": {},
            "key_metrics": {},
            "head_to_head": {}
        }
        
        # Calculate scores for each player
        for i, player in enumerate(players):
            score = self._calculate_theme_score(player, theme)
            battle_stats["player_scores"][f"player_{i+1}"] = {
                "name": player.get("player_name", "Unknown"),
                "score": score,
                "team": player.get("team_name", "Unknown")
            }
        
        # Calculate key metrics comparison
        for metric in metrics:
            if metric != "age":  # Skip age for key metrics comparison
                values = [player.get(metric, 0) for player in players]
                battle_stats["key_metrics"][metric] = {
                    "player_1": values[0],
                    "player_2": values[1],
                    "difference": values[0] - values[1]
                }
        
        # Calculate head-to-head comparison
        battle_stats["head_to_head"] = self._calculate_head_to_head_stats(players)
        
        return battle_stats

    def _calculate_head_to_head_stats(self, players: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate head-to-head comparison stats"""
        
        if len(players) < 2:
            return {}
        
        player1, player2 = players[0], players[1]
        
        return {
            "goals": {
                "player_1": player1.get("goals", 0),
                "player_2": player2.get("goals", 0),
                "winner": "player_1" if player1.get("goals", 0) > player2.get("goals", 0) else "player_2"
            },
            "assists": {
                "player_1": player1.get("assists", 0),
                "player_2": player2.get("assists", 0),
                "winner": "player_1" if player1.get("assists", 0) > player2.get("assists", 0) else "player_2"
            },
            "xG": {
                "player_1": player1.get("xG", 0),
                "player_2": player2.get("xG", 0),
                "winner": "player_1" if player1.get("xG", 0) > player2.get("xG", 0) else "player_2"
            },
            "xA": {
                "player_1": player1.get("xA", 0),
                "player_2": player2.get("xA", 0),
                "winner": "player_1" if player1.get("xA", 0) > player2.get("xA", 0) else "player_2"
            }
        }

    def _determine_winner(self, players: List[Dict[str, Any]], theme: BattleTheme, 
                         battle_stats: Dict[str, Any]) -> Dict[str, Any]:
        """Determine the winner of the battle"""
        
        scores = battle_stats["player_scores"]
        
        if scores["player_1"]["score"] > scores["player_2"]["score"]:
            return players[0]
        elif scores["player_2"]["score"] > scores["player_1"]["score"]:
            return players[1]
        else:
            # Tie-breaker: use goals + assists
            player1_total = players[0].get("goals", 0) + players[0].get("assists", 0)
            player2_total = players[1].get("goals", 0) + players[1].get("assists", 0)
            
            return players[0] if player1_total > player2_total else players[1]

    def _generate_battle_narrative(self, players: List[Dict[str, Any]], winner: Dict[str, Any], 
                                  theme: BattleTheme, battle_stats: Dict[str, Any]) -> str:
        """Generate compelling battle narrative"""
        
        if not self.model:
            return self._generate_fallback_narrative(players, winner, theme, battle_stats)
        
        player1, player2 = players[0], players[1]
        winner_name = winner.get("player_name", "Unknown")
        loser_name = player2.get("player_name", "Unknown") if winner == player1 else player1.get("player_name", "Unknown")
        
        prompt = f"""
        Generate a thrilling, dramatic narrative for a football Battle Royale competition.
        
        Theme: {theme.value}
        Description: {self.theme_criteria[theme]['description']}
        
        Player 1: {player1.get('player_name', 'Unknown')} ({player1.get('team_name', 'Unknown')})
        - Goals: {player1.get('goals', 0)}
        - Assists: {player1.get('assists', 0)}
        - xG: {player1.get('xG', 0)}
        - xA: {player1.get('xA', 0)}
        
        Player 2: {player2.get('player_name', 'Unknown')} ({player2.get('team_name', 'Unknown')})
        - Goals: {player2.get('goals', 0)}
        - Assists: {player2.get('assists', 0)}
        - xG: {player2.get('xG', 0)}
        - xA: {player2.get('xA', 0)}
        
        Winner: {winner_name}
        
        Requirements:
        1. Create a dramatic, engaging narrative
        2. Use the theme to drive the story
        3. Include specific statistics
        4. Build tension and excitement
        5. End with a clear winner
        6. Keep it under 300 words
        7. Use dramatic language and metaphors
        8. Make it shareable and engaging
        
        Generate the battle narrative:
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return self._generate_fallback_narrative(players, winner, theme, battle_stats)

    def _generate_fallback_narrative(self, players: List[Dict[str, Any]], winner: Dict[str, Any], 
                                    theme: BattleTheme, battle_stats: Dict[str, Any]) -> str:
        """Generate fallback narrative when AI is not available"""
        
        player1, player2 = players[0], players[1]
        winner_name = winner.get("player_name", "Unknown")
        loser_name = player2.get("player_name", "Unknown") if winner == player1 else player1.get("player_name", "Unknown")
        
        theme_hooks = self.battle_narratives[theme]
        hook = random.choice(theme_hooks)
        
        winner_goals = winner.get("goals", 0)
        winner_assists = winner.get("assists", 0)
        
        return f"""⚔️ BATTLE ROYALE: {theme.value} ⚔️

{winner_name} vs {loser_name} - {hook}!

In the ultimate showdown of {theme.value.lower()}, {winner_name} emerged victorious! 

The stats tell the story:
• {winner_name}: {winner_goals} goals, {winner_assists} assists
• {loser_name}: {player2.get('goals', 0) if winner == player1 else player1.get('goals', 0)} goals, {player2.get('assists', 0) if winner == player1 else player1.get('assists', 0)} assists

{winner_name} proved why they're the true {theme.value.lower()}! 👑

#BattleRoyale #FootballAnalytics #TheWinnerTakesItAll"""

    def _calculate_viral_potential(self, players: List[Dict[str, Any]], theme: BattleTheme, 
                                  battle_stats: Dict[str, Any]) -> float:
        """Calculate viral potential of the battle"""
        
        base_potential = 0.6
        
        # Theme popularity multiplier
        theme_multipliers = {
            BattleTheme.ONE_MAN_ARMY: 1.5,
            BattleTheme.MASTER_OF_CHAOS: 1.3,
            BattleTheme.SILENT_ASSASSIN: 1.2,
            BattleTheme.IRON_WALL: 1.1,
            BattleTheme.CREATIVE_GENIUS: 1.4,
            BattleTheme.SPEED_DEMON: 1.3,
            BattleTheme.CLUTCH_KING: 1.2,
            BattleTheme.YOUNG_GUN: 1.4,
            BattleTheme.VETERAN_WARRIOR: 1.1,
            BattleTheme.BREAKOUT_STAR: 1.3
        }
        
        theme_multiplier = theme_multipliers.get(theme, 1.0)
        
        # Player performance bonus
        total_goals = sum(player.get("goals", 0) for player in players)
        total_assists = sum(player.get("assists", 0) for player in players)
        performance_bonus = min(0.3, (total_goals + total_assists) * 0.01)
        
        # Close battle bonus (if scores are close)
        scores = battle_stats["player_scores"]
        score_diff = abs(scores["player_1"]["score"] - scores["player_2"]["score"])
        close_battle_bonus = 0.2 if score_diff < 0.1 else 0
        
        return min(1.0, base_potential * theme_multiplier + performance_bonus + close_battle_bonus)

    def generate_battle_royale_content(self, battle: BattleRoyale) -> Dict[str, Any]:
        """Generate content for a Battle Royale"""
        
        player1, player2 = battle.players[0], battle.players[1]
        winner = battle.winner
        
        # Generate title
        title = f"⚔️ BATTLE ROYALE: {battle.theme.value} ⚔️"
        
        # Generate content
        content = f"""{title}

{player1.get('player_name', 'Unknown')} vs {player2.get('player_name', 'Unknown')}

🏆 WINNER: {winner.get('player_name', 'Unknown')} ({winner.get('team_name', 'Unknown')})

📊 The Stats:
• {player1.get('player_name', 'Unknown')}: {player1.get('goals', 0)} goals, {player1.get('assists', 0)} assists
• {player2.get('player_name', 'Unknown')}: {player2.get('goals', 0)} goals, {player2.get('assists', 0)} assists

{battle.narrative}

#BattleRoyale #FootballAnalytics #TheWinnerTakesItAll #FootballStats"""
        
        # Generate hashtags
        hashtags = [
            "#BattleRoyale",
            "#FootballAnalytics", 
            "#TheWinnerTakesItAll",
            "#FootballStats",
            f"#{battle.theme.value.replace(' ', '')}"
        ]
        
        return {
            "title": title,
            "content": content,
            "hashtags": hashtags,
            "viral_potential": battle.viral_potential,
            "engagement_score": battle.viral_potential * 0.8,
            "monetization_potential": battle.viral_potential * 0.6
        }

    def create_tournament(self, players: List[Dict[str, Any]], theme: BattleTheme, 
                          league: str = "Premier League") -> List[BattleRoyale]:
        """Create a tournament of battles"""
        
        # Filter players for theme
        eligible_players = self._filter_players_by_theme(players, theme)
        
        if len(eligible_players) < 4:
            raise ValueError(f"Not enough players for tournament. Need at least 4, got {len(eligible_players)}")
        
        # Create bracket
        battles = []
        
        # Round 1: Quarterfinals
        quarterfinals = eligible_players[:8]  # Top 8 players
        for i in range(0, len(quarterfinals), 2):
            if i + 1 < len(quarterfinals):
                battle_players = [quarterfinals[i], quarterfinals[i + 1]]
                battle = self.create_battle_royale(theme, battle_players, league)
                battles.append(battle)
        
        return battles

    def get_theme_suggestions(self, players: List[Dict[str, Any]]) -> List[Tuple[BattleTheme, float]]:
        """Get theme suggestions based on available players"""
        
        theme_scores = []
        
        for theme in BattleTheme:
            eligible_players = self._filter_players_by_theme(players, theme)
            
            if len(eligible_players) >= 2:
                # Calculate average theme score
                total_score = sum(self._calculate_theme_score(player, theme) for player in eligible_players)
                avg_score = total_score / len(eligible_players)
                
                # Bonus for having more eligible players
                player_bonus = min(0.2, len(eligible_players) * 0.02)
                
                final_score = avg_score + player_bonus
                theme_scores.append((theme, final_score))
        
        # Sort by score
        theme_scores.sort(key=lambda x: x[1], reverse=True)
        
        return theme_scores[:5]  # Top 5 suggestions

# Example usage
if __name__ == "__main__":
    # Initialize battle royale engine
    engine = BattleRoyaleEngine()
    
    # Mock players data
    mock_players = [
        {
            "player_name": "Erling Haaland",
            "team_name": "Manchester City",
            "position": "FW",
            "age": 23,
            "goals": 27,
            "assists": 5,
            "xG": 25.2,
            "xA": 4.1,
            "dribbles_completed": 15,
            "key_passes": 8,
            "progressive_passes": 45,
            "tackles": 2,
            "interceptions": 1,
            "duels_won": 25,
            "aerial_duels_won": 18,
            "pass_accuracy": 78
        },
        {
            "player_name": "Kylian Mbappé",
            "team_name": "PSG",
            "position": "FW",
            "age": 25,
            "goals": 29,
            "assists": 7,
            "xG": 26.8,
            "xA": 6.2,
            "dribbles_completed": 28,
            "key_passes": 12,
            "progressive_passes": 52,
            "tackles": 3,
            "interceptions": 2,
            "duels_won": 32,
            "aerial_duels_won": 12,
            "pass_accuracy": 82
        }
    ]
    
    # Create a battle royale
    battle = engine.create_battle_royale(BattleTheme.ONE_MAN_ARMY, mock_players)
    
    print(f"Theme: {battle.theme.value}")
    print(f"Players: {[p['player_name'] for p in battle.players]}")
    print(f"Winner: {battle.winner['player_name']}")
    print(f"Viral Potential: {battle.viral_potential}")
    print(f"Narrative: {battle.narrative}")
    
    # Generate content
    content = engine.generate_battle_royale_content(battle)
    print(f"\nContent:\n{content['content']}")
