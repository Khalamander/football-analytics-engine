#!/usr/bin/env python3
"""
Run the $100K+ Viral Content Empire
"""
import os
import asyncio
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from integration.viral_content_empire import ViralContentEmpire

async def main():
    """Run the empire"""
    
    print("🚀 Starting the $100K+ Viral Content Empire...")
    print("=" * 60)
    
    # Set API key
    # Load API key from environment
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it in your environment")
        print("   Example: export GEMINI_API_KEY=your_api_key_here")
        return
    os.environ['GEMINI_API_KEY'] = api_key
    
    # Initialize empire
    empire = ViralContentEmpire()
    
    # Run daily empire
    daily_summary = await empire.run_empire_daily()
    
    # Show results
    print("\n🏆 EMPIRE RESULTS:")
    print("=" * 60)
    
    campaign = daily_summary['campaign']
    print(f"📊 Campaign: {campaign.name}")
    print(f"🎯 Theme: {campaign.theme}")
    print(f"📝 Content Pieces: {len(campaign.content_pieces)}")
    print(f"⚔️ Battle Royales: {len(campaign.battle_royales)}")
    print(f"💰 Moneyball Analyses: {len(campaign.moneyball_analyses)}")
    print(f"📱 Social Posts: {len(campaign.social_posts)}")
    print(f"👀 Expected Reach: {campaign.expected_reach:,}")
    print(f"💵 Monetization Potential: ${campaign.monetization_potential:,.2f}")
    
    # Show sample content
    if campaign.content_pieces:
        print(f"\n🔥 SAMPLE VIRAL CONTENT:")
        print("=" * 60)
        sample = campaign.content_pieces[0]
        print(f"Title: {sample.title}")
        print(f"Content: {sample.content}")
        print(f"Hashtags: {' '.join(sample.hashtags)}")
        print(f"Engagement Score: {sample.engagement_score:.2f}")
        print(f"Monetization Potential: {sample.monetization_potential:.2f}")
    
    # Show battle royale
    if campaign.battle_royales:
        print(f"\n⚔️ SAMPLE BATTLE ROYALE:")
        print("=" * 60)
        battle = campaign.battle_royales[0]
        print(f"Theme: {battle.theme.value}")
        print(f"Players: {[p['player_name'] for p in battle.players]}")
        print(f"Winner: {battle.winner['player_name']}")
        print(f"Viral Potential: {battle.viral_potential:.2f}")
        print(f"Narrative: {battle.narrative[:200]}...")
    
    # Show moneyball analysis
    if campaign.moneyball_analyses:
        print(f"\n💰 SAMPLE MONEYBALL ANALYSIS:")
        print("=" * 60)
        analysis = campaign.moneyball_analyses[0]
        print(f"Player: {analysis.player['player_name']}")
        print(f"Market Value: ${analysis.estimated_market_value:.1f}M")
        print(f"Performance Value: ${analysis.performance_value:.1f}M")
        print(f"Value Ratio: {analysis.value_ratio:.2f}")
        print(f"Category: {analysis.category.value}")
        print(f"Investment Potential: {analysis.investment_potential:.2f}")
        print(f"Recommendation: {analysis.recommendation}")
    
    # Show empire metrics
    dashboard = daily_summary['dashboard']
    print(f"\n🏆 EMPIRE DASHBOARD:")
    print("=" * 60)
    print(f"Empire Value: ${empire._calculate_empire_value():,.2f}")
    print(f"Content Velocity: {dashboard['content_velocity']:.1f} pieces/day")
    print(f"Viral Potential: {dashboard['viral_potential']:.2f}")
    print(f"Monetization Score: {dashboard['monetization_score']:.2f}")
    print(f"Market Opportunities: {dashboard['market_opportunities']}")
    print(f"Active Platforms: {dashboard['platforms_active']}")
    
    # Show monetization report
    report = daily_summary['monetization_report']
    print(f"\n💰 REVENUE STREAMS:")
    print("=" * 60)
    for stream, value in report['revenue_streams'].items():
        print(f"{stream.replace('_', ' ').title()}: ${value:,.2f}")
    
    print(f"\n📈 RECOMMENDATIONS:")
    print("=" * 60)
    for recommendation in report['recommendations']:
        print(f"• {recommendation}")
    
    print(f"\n🎉 EMPIRE STATUS: ACTIVE AND PROFITABLE!")
    print("=" * 60)
    print("Your $100K+ Football Analytics Empire is ready to dominate!")
    print("🚀 Ready to create viral content, discover undervalued players,")
    print("⚔️ Generate battle royales, and build a content empire!")

if __name__ == "__main__":
    asyncio.run(main())
