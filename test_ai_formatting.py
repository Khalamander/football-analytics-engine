#!/usr/bin/env python3
"""
Test script to verify AI analysis formatting
"""
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from ai.enhanced_ai_engine_v2 import EnhancedAIEngineV2

def test_ai_formatting():
    """Test AI analysis formatting."""
    
    # Set API key
    # Load API key from environment
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("❌ GEMINI_API_KEY not set. Please set it in your environment")
        return
    os.environ["GEMINI_API_KEY"] = api_key
    
    print("🧪 Testing AI Analysis Formatting")
    print("=" * 50)
    
    # Initialize AI engine
    try:
        ai_engine = EnhancedAIEngineV2()
        print(f"✅ AI Engine initialized: {ai_engine.enabled}")
    except Exception as e:
        print(f"❌ Failed to initialize AI Engine: {e}")
        return
    
    # Test query
    query = "Who are the top 5 goal scorers in the Premier League?"
    
    print(f"\n🔍 Query: {query}")
    print("-" * 50)
    
    try:
        result = ai_engine.process_query(query)
        
        if result.get('success'):
            print(f"✅ AI Processing: SUCCESS")
            
            # Test the formatting logic
            analysis = result.get('analysis')
            if isinstance(analysis, dict):
                print(f"\n📝 Formatted Analysis:")
                print(f"**🤖 AI Analysis:**")
                
                # Main analysis
                if 'analysis' in analysis:
                    print(f"**📝 Analysis:**\n{analysis['analysis']}")
                
                # Insights
                if 'insights' in analysis and analysis['insights']:
                    print(f"\n**💡 Key Insights:**")
                    for insight in analysis['insights']:
                        print(f"• {insight}")
                
                # Recommendations
                if 'recommendations' in analysis and analysis['recommendations']:
                    print(f"\n**🎯 Recommendations:**")
                    for rec in analysis['recommendations']:
                        print(f"• {rec}")
                
                # Follow-up questions
                if 'follow_up_questions' in analysis and analysis['follow_up_questions']:
                    print(f"\n**❓ Suggested Follow-up Questions:**")
                    for question in analysis['follow_up_questions']:
                        print(f"• {question}")
                
                # Visualization suggestions
                if 'visualization_suggestions' in analysis and analysis['visualization_suggestions']:
                    viz_suggestions = analysis['visualization_suggestions']
                    print(f"\n**📈 Visualization Suggestions:**")
                    if isinstance(viz_suggestions, dict):
                        print(f"• **Chart Type:** {viz_suggestions.get('type', 'N/A')}")
                        if 'parameters' in viz_suggestions:
                            params = viz_suggestions['parameters']
                            print(f"• **Title:** {params.get('title', 'N/A')}")
                            print(f"• **X-Axis:** {params.get('x_axis', 'N/A')}")
                            print(f"• **Y-Axis:** {params.get('y_axis', 'N/A')}")
            else:
                print(f"❌ Analysis is not a dictionary: {type(analysis)}")
                
        else:
            print(f"❌ AI Processing: FAILED")
            print(f"🚨 Error: {result.get('error', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"\n🎉 AI Formatting Test Complete!")

if __name__ == "__main__":
    test_ai_formatting()
