#!/usr/bin/env python3
"""
Social Media Automation Engine - Viral Content Distribution
Automatically creates and schedules content across platforms
"""
import os
import json
import schedule
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import google.generativeai as genai
import requests
from PIL import Image, ImageDraw, ImageFont
import io
import base64

@dataclass
class SocialMediaPost:
    platform: str
    content: str
    hashtags: List[str]
    image_url: Optional[str]
    scheduled_time: datetime
    engagement_score: float
    monetization_potential: float
    post_id: Optional[str] = None

@dataclass
class ContentCalendar:
    date: datetime
    posts: List[SocialMediaPost]
    theme: str
    engagement_target: float

class SocialMediaAutomation:
    """Automated social media content creation and distribution"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.getenv('GEMINI_API_KEY')
        if self.api_key:
            genai.configure(api_key=self.api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None
        
        # Platform-specific configurations
        self.platform_configs = {
            'twitter': {
                'max_chars': 280,
                'hashtag_limit': 5,
                'image_size': (1200, 675),
                'optimal_post_times': ['09:00', '12:00', '15:00', '18:00'],
                'engagement_multiplier': 1.2
            },
            'instagram': {
                'max_chars': 2200,
                'hashtag_limit': 30,
                'image_size': (1080, 1080),
                'optimal_post_times': ['08:00', '11:00', '14:00', '17:00'],
                'engagement_multiplier': 1.5
            },
            'linkedin': {
                'max_chars': 3000,
                'hashtag_limit': 5,
                'image_size': (1200, 627),
                'optimal_post_times': ['08:00', '12:00', '17:00'],
                'engagement_multiplier': 1.0
            },
            'tiktok': {
                'max_chars': 300,
                'hashtag_limit': 10,
                'image_size': (1080, 1920),
                'optimal_post_times': ['09:00', '12:00', '15:00', '18:00', '21:00'],
                'engagement_multiplier': 2.0
            }
        }
        
        # Content templates for different platforms
        self.content_templates = {
            'twitter': {
                'hidden_gem': "🔥 BREAKING: {player} is CRIMINALLY undervalued at {value}M!\n\n{stats}\n\n{insight}\n\n{hashtags}",
                'battle_royale': "⚔️ BATTLE ROYALE: {player1} vs {player2}\n\n🏆 WINNER: {winner}\n\n{stats}\n\n{hashtags}",
                'moneyball': "💰 MONEYBALL ALERT: {player} costs {cost}M but performs like a {value}M player!\n\n{analysis}\n\n{hashtags}",
                'prediction': "🔮 BOLD PREDICTION: {player} will be worth {value}M by {timeframe}!\n\n{reasoning}\n\n{hashtags}"
            },
            'instagram': {
                'hidden_gem': "🔥 HIDDEN GEM ALERT 🔥\n\n{player} is flying under the radar! 💎\n\n📊 STATS:\n{stats}\n\n💡 INSIGHT:\n{insight}\n\n{hashtags}",
                'battle_royale': "⚔️ BATTLE ROYALE ⚔️\n\n{player1} vs {player2}\n\n🏆 WINNER: {winner}\n\n📊 THE NUMBERS:\n{stats}\n\n{hashtags}",
                'moneyball': "💰 MONEYBALL ANALYSIS 💰\n\n{player} is the ULTIMATE value signing! 📈\n\n📊 PERFORMANCE:\n{analysis}\n\n{hashtags}",
                'prediction': "🔮 CRYSTAL BALL 🔮\n\n{player} will DOMINATE next season! ⚡\n\n📈 PREDICTION:\n{reasoning}\n\n{hashtags}"
            },
            'linkedin': {
                'hidden_gem': "Professional Analysis: {player} represents exceptional value in the current market.\n\nKey Performance Indicators:\n{stats}\n\nMarket Insight: {insight}\n\nInvestment Recommendation: {recommendation}\n\n{hashtags}",
                'battle_royale': "Head-to-Head Analysis: {player1} vs {player2}\n\nPerformance Comparison:\n{stats}\n\nWinner Analysis: {winner}\n\n{hashtags}",
                'moneyball': "Market Analysis: {player} demonstrates significant undervaluation.\n\nFinancial Metrics:\n{analysis}\n\nInvestment Opportunity: {recommendation}\n\n{hashtags}",
                'prediction': "Market Forecast: {player} shows strong growth potential.\n\nPrediction Analysis:\n{reasoning}\n\nInvestment Timeline: {timeframe}\n\n{hashtags}"
            },
            'tiktok': {
                'hidden_gem': "POV: You discover a hidden gem 💎\n\n{player} is CRIMINALLY undervalued! 🔥\n\n{stats}\n\n{insight}\n\n{hashtags}",
                'battle_royale': "Battle Royale: {player1} vs {player2} ⚔️\n\n{winner} WINS! 👑\n\n{stats}\n\n{hashtags}",
                'moneyball': "Moneyball moment 💰\n\n{player} = BEST VALUE! 📈\n\n{analysis}\n\n{hashtags}",
                'prediction': "Crystal ball says... 🔮\n\n{player} will be WORTH {value}M! ⚡\n\n{reasoning}\n\n{hashtags}"
            }
        }
        
        # Viral hooks and phrases
        self.viral_hooks = [
            "This will BLOW your mind",
            "You won't believe this",
            "The stats don't lie",
            "This changes everything",
            "Mind = BLOWN",
            "This is INSANE",
            "Game changer alert",
            "Revolutionary discovery",
            "Breaking the internet",
            "Viral moment incoming"
        ]
        
        # Engagement boosters
        self.engagement_boosters = [
            "Double tap if you agree! 👆",
            "Comment your thoughts below! 💬",
            "Share this with a friend! 📤",
            "Tag someone who needs to see this! 👥",
            "Save this for later! 💾",
            "Follow for more insights! 👀"
        ]

    def create_viral_post(self, content_data: Dict[str, Any], platform: str, 
                         content_type: str = "auto") -> SocialMediaPost:
        """Create a viral post for a specific platform"""
        
        config = self.platform_configs[platform]
        template = self.content_templates[platform].get(content_type, 
                                                       self.content_templates[platform]['hidden_gem'])
        
        # Generate content
        content = self._generate_platform_content(content_data, template, platform, content_type)
        
        # Generate hashtags
        hashtags = self._generate_platform_hashtags(content_data, platform, content_type)
        
        # Create image
        image_url = self._create_post_image(content_data, platform, content_type)
        
        # Calculate optimal posting time
        scheduled_time = self._calculate_optimal_time(platform)
        
        # Calculate engagement score
        engagement_score = self._calculate_engagement_score(content_data, platform, content_type)
        
        # Calculate monetization potential
        monetization_potential = self._calculate_monetization_potential(content_data, platform)
        
        return SocialMediaPost(
            platform=platform,
            content=content,
            hashtags=hashtags,
            image_url=image_url,
            scheduled_time=scheduled_time,
            engagement_score=engagement_score,
            monetization_potential=monetization_potential
        )

    def _generate_platform_content(self, content_data: Dict[str, Any], template: str, 
                                   platform: str, content_type: str) -> str:
        """Generate platform-specific content"""
        
        # Extract data
        player = content_data.get('player', {})
        players = content_data.get('players', [])
        
        if players:
            player1 = players[0] if len(players) > 0 else {}
            player2 = players[1] if len(players) > 1 else {}
        else:
            player1 = player2 = player
        
        # Generate content based on type
        if content_type == "hidden_gem":
            content = self._generate_hidden_gem_content(player, template, platform)
        elif content_type == "battle_royale":
            content = self._generate_battle_royale_content(player1, player2, template, platform)
        elif content_type == "moneyball":
            content = self._generate_moneyball_content(player, template, platform)
        elif content_type == "prediction":
            content = self._generate_prediction_content(player, template, platform)
        else:
            content = self._generate_general_content(player, template, platform)
        
        # Add viral hook
        hook = self._select_viral_hook(content_data, platform)
        content = f"{hook}! {content}"
        
        # Add engagement booster
        booster = self._select_engagement_booster(platform)
        content = f"{content}\n\n{booster}"
        
        # Ensure character limit
        max_chars = self.platform_configs[platform]['max_chars']
        if len(content) > max_chars:
            content = content[:max_chars-3] + "..."
        
        return content

    def _generate_hidden_gem_content(self, player: Dict[str, Any], template: str, platform: str) -> str:
        """Generate hidden gem content"""
        
        name = player.get('player_name', 'Unknown Player')
        team = player.get('team_name', 'Unknown Team')
        league = player.get('league_name', 'Unknown League')
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        xg = player.get('xG', 0)
        
        # Mock market value
        estimated_value = self._estimate_market_value(player)
        
        stats = f"• {goals} goals, {assists} assists\n• {xg} xG\n• {team} ({league})"
        insight = f"{name} is performing WAY above their market value of {estimated_value:.1f}M!"
        
        return template.format(
            player=name,
            value=estimated_value,
            stats=stats,
            insight=insight,
            hashtags=""
        )

    def _generate_battle_royale_content(self, player1: Dict[str, Any], player2: Dict[str, Any], 
                                        template: str, platform: str) -> str:
        """Generate battle royale content"""
        
        name1 = player1.get('player_name', 'Player 1')
        name2 = player2.get('player_name', 'Player 2')
        team1 = player1.get('team_name', 'Team 1')
        team2 = player2.get('team_name', 'Team 2')
        
        goals1 = player1.get('goals', 0)
        goals2 = player2.get('goals', 0)
        assists1 = player1.get('assists', 0)
        assists2 = player2.get('assists', 0)
        
        # Determine winner
        total1 = goals1 + assists1
        total2 = goals2 + assists2
        
        if total1 > total2:
            winner = name1
        elif total2 > total1:
            winner = name2
        else:
            winner = "It's a TIE"
        
        stats = f"• {name1}: {goals1} goals, {assists1} assists\n• {name2}: {goals2} goals, {assists2} assists"
        
        return template.format(
            player1=name1,
            player2=name2,
            winner=winner,
            stats=stats,
            hashtags=""
        )

    def _generate_moneyball_content(self, player: Dict[str, Any], template: str, platform: str) -> str:
        """Generate Moneyball content"""
        
        name = player.get('player_name', 'Unknown Player')
        team = player.get('team_name', 'Unknown Team')
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        
        estimated_value = self._estimate_market_value(player)
        performance_value = estimated_value * 1.5  # Assume 50% undervalued
        
        analysis = f"• {goals} goals, {assists} assists\n• Market value: {estimated_value:.1f}M\n• Performance value: {performance_value:.1f}M"
        recommendation = f"{name} is the ULTIMATE value signing!"
        
        return template.format(
            player=name,
            cost=estimated_value,
            value=performance_value,
            analysis=analysis,
            recommendation=recommendation,
            hashtags=""
        )

    def _generate_prediction_content(self, player: Dict[str, Any], template: str, platform: str) -> str:
        """Generate prediction content"""
        
        name = player.get('player_name', 'Unknown Player')
        age = player.get('age', 25)
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        
        current_value = self._estimate_market_value(player)
        predicted_value = current_value * 2.0  # Predict doubling in value
        timeframe = "next season"
        
        reasoning = f"• {age} years old\n• {goals} goals, {assists} assists\n• Prime age for growth"
        
        return template.format(
            player=name,
            value=predicted_value,
            timeframe=timeframe,
            reasoning=reasoning,
            hashtags=""
        )

    def _generate_general_content(self, player: Dict[str, Any], template: str, platform: str) -> str:
        """Generate general content"""
        
        name = player.get('player_name', 'Unknown Player')
        team = player.get('team_name', 'Unknown Team')
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        
        stats = f"• {goals} goals, {assists} assists\n• {team}"
        insight = f"{name} is having an incredible season!"
        
        return template.format(
            player=name,
            stats=stats,
            insight=insight,
            hashtags=""
        )

    def _generate_platform_hashtags(self, content_data: Dict[str, Any], platform: str, 
                                   content_type: str) -> List[str]:
        """Generate platform-specific hashtags"""
        
        config = self.platform_configs[platform]
        max_hashtags = config['hashtag_limit']
        
        # Base hashtags
        hashtags = [
            "#FootballAnalytics",
            "#DataDriven",
            "#FootballStats"
        ]
        
        # Content type specific hashtags
        if content_type == "hidden_gem":
            hashtags.extend(["#HiddenGems", "#Undervalued", "#FootballTalent"])
        elif content_type == "battle_royale":
            hashtags.extend(["#BattleRoyale", "#HeadToHead", "#FootballShowdown"])
        elif content_type == "moneyball":
            hashtags.extend(["#Moneyball", "#ValueSigning", "#FootballInvestment"])
        elif content_type == "prediction":
            hashtags.extend(["#FootballPrediction", "#FutureStar", "#CrystalBall"])
        
        # League specific hashtags
        league = content_data.get('league', 'Premier League')
        if 'Premier League' in league:
            hashtags.extend(["#PremierLeague", "#EPL", "#PL"])
        elif 'La Liga' in league:
            hashtags.extend(["#LaLiga", "#SpanishFootball"])
        elif 'Bundesliga' in league:
            hashtags.extend(["#Bundesliga", "#GermanFootball"])
        elif 'Serie A' in league:
            hashtags.extend(["#SerieA", "#ItalianFootball"])
        
        # Platform specific hashtags
        if platform == "tiktok":
            hashtags.extend(["#FootballTok", "#SoccerTok", "#FYP"])
        elif platform == "instagram":
            hashtags.extend(["#Football", "#Soccer", "#BeautifulGame"])
        
        return hashtags[:max_hashtags]

    def _create_post_image(self, content_data: Dict[str, Any], platform: str, 
                          content_type: str) -> Optional[str]:
        """Create an image for the post"""
        
        try:
            config = self.platform_configs[platform]
            size = config['image_size']
            
            # Create image
            image = Image.new('RGB', size, color='white')
            draw = ImageDraw.Draw(image)
            
            # Try to load a font
            try:
                font = ImageFont.truetype("arial.ttf", 40)
                title_font = ImageFont.truetype("arial.ttf", 60)
            except:
                font = ImageFont.load_default()
                title_font = ImageFont.load_default()
            
            # Add content based on type
            if content_type == "hidden_gem":
                title = "🔥 HIDDEN GEM ALERT 🔥"
                player = content_data.get('player', {})
                name = player.get('player_name', 'Unknown Player')
                stats = f"{player.get('goals', 0)} goals, {player.get('assists', 0)} assists"
            elif content_type == "battle_royale":
                title = "⚔️ BATTLE ROYALE ⚔️"
                players = content_data.get('players', [])
                if len(players) >= 2:
                    name = f"{players[0].get('player_name', 'Player 1')} vs {players[1].get('player_name', 'Player 2')}"
                else:
                    name = "Player 1 vs Player 2"
                stats = "Head-to-Head Showdown"
            else:
                title = "📊 FOOTBALL ANALYTICS 📊"
                player = content_data.get('player', {})
                name = player.get('player_name', 'Unknown Player')
                stats = f"{player.get('goals', 0)} goals, {player.get('assists', 0)} assists"
            
            # Draw title
            title_bbox = draw.textbbox((0, 0), title, font=title_font)
            title_width = title_bbox[2] - title_bbox[0]
            title_x = (size[0] - title_width) // 2
            draw.text((title_x, 50), title, fill='black', font=title_font)
            
            # Draw player name
            name_bbox = draw.textbbox((0, 0), name, font=font)
            name_width = name_bbox[2] - name_bbox[0]
            name_x = (size[0] - name_width) // 2
            draw.text((name_x, 150), name, fill='black', font=font)
            
            # Draw stats
            stats_bbox = draw.textbbox((0, 0), stats, font=font)
            stats_width = stats_bbox[2] - stats_bbox[0]
            stats_x = (size[0] - stats_width) // 2
            draw.text((stats_x, 200), stats, fill='gray', font=font)
            
            # Save image
            image_path = f"temp_post_image_{platform}_{content_type}.png"
            image.save(image_path)
            
            return image_path
            
        except Exception as e:
            print(f"Error creating image: {e}")
            return None

    def _calculate_optimal_time(self, platform: str) -> datetime:
        """Calculate optimal posting time for platform"""
        
        optimal_times = self.platform_configs[platform]['optimal_post_times']
        
        # Select a random optimal time
        selected_time = random.choice(optimal_times)
        
        # Parse time
        hour, minute = map(int, selected_time.split(':'))
        
        # Create datetime for today
        now = datetime.now()
        optimal_datetime = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        # If time has passed today, schedule for tomorrow
        if optimal_datetime <= now:
            optimal_datetime += timedelta(days=1)
        
        return optimal_datetime

    def _calculate_engagement_score(self, content_data: Dict[str, Any], platform: str, 
                                   content_type: str) -> float:
        """Calculate engagement score"""
        
        base_score = 0.5
        
        # Platform multiplier
        platform_multiplier = self.platform_configs[platform]['engagement_multiplier']
        
        # Content type multipliers
        type_multipliers = {
            "battle_royale": 1.5,
            "hidden_gem": 1.3,
            "moneyball": 1.2,
            "prediction": 1.1
        }
        
        type_multiplier = type_multipliers.get(content_type, 1.0)
        
        # Player performance bonus
        player = content_data.get('player', {})
        goals = player.get('goals', 0)
        assists = player.get('assists', 0)
        performance_bonus = min(0.3, (goals + assists) * 0.01)
        
        return min(1.0, base_score * platform_multiplier * type_multiplier + performance_bonus)

    def _calculate_monetization_potential(self, content_data: Dict[str, Any], platform: str) -> float:
        """Calculate monetization potential"""
        
        base_potential = 0.3
        
        # Platform multipliers
        platform_multipliers = {
            'tiktok': 1.5,
            'instagram': 1.3,
            'twitter': 1.0,
            'linkedin': 0.8
        }
        
        platform_multiplier = platform_multipliers.get(platform, 1.0)
        
        # Player value bonus
        player = content_data.get('player', {})
        estimated_value = self._estimate_market_value(player)
        value_bonus = min(0.4, estimated_value * 0.01)
        
        return min(1.0, base_potential * platform_multiplier + value_bonus)

    def _estimate_market_value(self, player: Dict[str, Any]) -> float:
        """Estimate player market value"""
        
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
            'FW': 1.3, 'ST': 1.4, 'AM': 1.2,
            'MF': 1.0, 'CM': 1.0, 'DM': 0.9,
            'DF': 0.8, 'CB': 0.7, 'LB': 0.9, 'RB': 0.9,
            'GK': 0.6
        }
        
        position_multiplier = position_multipliers.get(position, 1.0)
        
        return base_value * age_multiplier * position_multiplier

    def _select_viral_hook(self, content_data: Dict[str, Any], platform: str) -> str:
        """Select appropriate viral hook"""
        
        return random.choice(self.viral_hooks)

    def _select_engagement_booster(self, platform: str) -> str:
        """Select engagement booster for platform"""
        
        return random.choice(self.engagement_boosters)

    def create_content_calendar(self, content_pieces: List[Dict[str, Any]], 
                              days_ahead: int = 7) -> List[ContentCalendar]:
        """Create a content calendar"""
        
        calendars = []
        
        for i in range(days_ahead):
            date = datetime.now() + timedelta(days=i)
            
            # Select content for this day
            daily_content = random.sample(content_pieces, min(3, len(content_pieces)))
            
            # Create posts for different platforms
            posts = []
            for content_data in daily_content:
                for platform in ['twitter', 'instagram', 'linkedin']:
                    post = self.create_viral_post(content_data, platform)
                    posts.append(post)
            
            # Determine theme
            theme = self._determine_daily_theme(date)
            
            # Calculate engagement target
            engagement_target = sum(post.engagement_score for post in posts) / len(posts) if posts else 0
            
            calendar = ContentCalendar(
                date=date,
                posts=posts,
                theme=theme,
                engagement_target=engagement_target
            )
            
            calendars.append(calendar)
        
        return calendars

    def _determine_daily_theme(self, date: datetime) -> str:
        """Determine daily content theme"""
        
        themes = [
            "Monday Motivation",
            "Tactical Tuesday",
            "Wildcard Wednesday",
            "Throwback Thursday",
            "Feature Friday",
            "Stats Saturday",
            "Sunday Showdown"
        ]
        
        return themes[date.weekday()]

    def schedule_posts(self, posts: List[SocialMediaPost]) -> None:
        """Schedule posts for automatic posting"""
        
        for post in posts:
            schedule.every().day.at(post.scheduled_time.strftime("%H:%M")).do(
                self._post_to_social_media, post
            )
        
        # Keep the scheduler running
        while True:
            schedule.run_pending()
            time.sleep(60)

    def _post_to_social_media(self, post: SocialMediaPost) -> None:
        """Post to social media platform"""
        
        print(f"Posting to {post.platform}: {post.content[:50]}...")
        
        # This would integrate with actual social media APIs
        # For now, just log the post
        with open("posted_content.log", "a") as f:
            f.write(f"{datetime.now()}: {post.platform} - {post.content}\n")

    def generate_viral_campaign(self, content_data: List[Dict[str, Any]], 
                               campaign_duration: int = 7) -> Dict[str, Any]:
        """Generate a complete viral campaign"""
        
        campaign = {
            "name": f"Viral Football Campaign - {datetime.now().strftime('%Y-%m-%d')}",
            "duration": campaign_duration,
            "platforms": list(self.platform_configs.keys()),
            "content_pieces": [],
            "expected_reach": 0,
            "expected_engagement": 0,
            "monetization_potential": 0
        }
        
        # Create content for each platform
        for platform in campaign["platforms"]:
            for content_data_item in content_data:
                post = self.create_viral_post(content_data_item, platform)
                campaign["content_pieces"].append(post)
        
        # Calculate campaign metrics
        campaign["expected_reach"] = len(campaign["content_pieces"]) * 1000  # Mock reach
        campaign["expected_engagement"] = sum(post.engagement_score for post in campaign["content_pieces"])
        campaign["monetization_potential"] = sum(post.monetization_potential for post in campaign["content_pieces"])
        
        return campaign

# Example usage
if __name__ == "__main__":
    # Initialize social media automation
    automation = SocialMediaAutomation()
    
    # Mock content data
    mock_content = {
        "player": {
            "player_name": "Bukayo Saka",
            "team_name": "Arsenal",
            "league_name": "Premier League",
            "position": "FW",
            "age": 22,
            "goals": 16,
            "assists": 9,
            "xG": 15.5,
            "xA": 8.2
        },
        "league": "Premier League"
    }
    
    # Create viral post
    post = automation.create_viral_post(mock_content, "twitter", "hidden_gem")
    
    print(f"Platform: {post.platform}")
    print(f"Content: {post.content}")
    print(f"Hashtags: {post.hashtags}")
    print(f"Scheduled Time: {post.scheduled_time}")
    print(f"Engagement Score: {post.engagement_score}")
    print(f"Monetization Potential: {post.monetization_potential}")
    
    # Generate campaign
    campaign = automation.generate_viral_campaign([mock_content])
    print(f"\nCampaign: {campaign['name']}")
    print(f"Expected Reach: {campaign['expected_reach']}")
    print(f"Expected Engagement: {campaign['expected_engagement']}")
    print(f"Monetization Potential: {campaign['monetization_potential']}")
