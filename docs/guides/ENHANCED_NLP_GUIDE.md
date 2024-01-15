# Enhanced NLP System Guide

## Overview

The Enhanced NLP System for the Football Analytics Engine provides sophisticated natural language processing capabilities with advanced intent recognition, entity extraction, and intelligent visualization selection.

## Architecture

### Components

1. **AdvancedQueryProcessor** (`src/advanced_nlp_backend.py`)
   - Sophisticated intent classification with confidence scoring
   - Advanced entity extraction for players, teams, leagues, and metrics
   - Intelligent visualization type selection
   - Advanced metrics detection and processing

2. **EnhancedAIEngineV2** (`src/enhanced_ai_engine_v2.py`)
   - Integration with Google Gemini API
   - Comprehensive system prompt with football expertise
   - Structured JSON response generation
   - Advanced visualization creation

## Features

### Intent Classification

The system recognizes 8 different intent types:

1. **player_search** - Finding and searching for players
2. **player_comparison** - Comparing players against each other
3. **team_analysis** - Analyzing team performance and statistics
4. **league_analysis** - League-wide analysis and comparisons
5. **advanced_metrics** - Analysis using advanced football metrics
6. **visualization** - Creating charts and visualizations
7. **insights** - Generating AI-powered insights and recommendations
8. **statistical_analysis** - Statistical analysis and correlations

### Entity Extraction

The system extracts various entities from queries:

- **Player Names**: "Messi", "Ronaldo", "Bukayo Saka"
- **Team Names**: "Arsenal", "Chelsea", "Real Madrid"
- **League Names**: "Premier League", "La Liga", "Bundesliga"
- **Positions**: "striker", "midfielder", "defender", "goalkeeper"
- **Metrics**: "goals", "assists", "xG", "progressive passes"

### Advanced Metrics Detection

The system recognizes and processes advanced football metrics:

- **Expected Goals (xG)**: "expected goals", "xg", "xG"
- **Expected Assists (xA)**: "expected assists", "xa", "xA"
- **Progressive Passes**: "progressive", "forward", "advancing"
- **Key Passes**: "key pass", "chance creation"
- **Pressures**: "pressure", "pressing", "press"
- **Aerial Duels**: "aerial", "air", "heading"
- **Tackles**: "tackle", "tackling", "defensive"
- **Pass Accuracy**: "pass accuracy", "passing accuracy"
- **Possession**: "possession", "ball control"
- **Defensive Actions**: "defensive", "defense", "defending"
- **Through Balls**: "through ball", "through pass"
- **Crosses**: "cross", "crosses", "crossing"
- **Dribbles**: "dribble", "dribbling", "take on"
- **Interceptions**: "interception", "intercept", "steal"

### Visualization Selection

The system intelligently selects appropriate visualizations:

- **Radar Charts**: Player comparisons, multi-dimensional analysis
- **Bar Charts**: Rankings, top performers, team comparisons
- **Scatter Plots**: Correlations, relationships, distributions
- **Heatmaps**: Performance matrices, intensity analysis
- **Line Charts**: Trends, timelines, performance over time
- **Pie Charts**: Distributions, percentages, compositions
- **Network Graphs**: Player connections, team relationships
- **Formation Heatmaps**: Tactical analysis, positioning
- **Comparison Matrices**: Similarity analysis, statistical comparisons

## Usage Examples

### Basic Player Search

```python
query = "Show me the top 10 goal scorers in Premier League"
intent = nlp_processor.parse_query(query)
# Result: player_search with limit=10, league="Premier League", viz_type="bar"
```

### Player Comparison

```python
query = "Compare Messi and Ronaldo performance"
intent = nlp_processor.parse_query(query)
# Result: player_comparison with entities={"player_name": "Messi and Ronaldo"}, viz_type="radar"
```

### Advanced Metrics Analysis

```python
query = "Find players with high xG but low actual goals"
intent = nlp_processor.parse_query(query)
# Result: advanced_metrics with advanced_metrics=["expected_goals"], viz_type="scatter"
```

### Visualization Requests

```python
query = "Create a radar chart comparing top midfielders"
intent = nlp_processor.parse_query(query)
# Result: visualization with position="CM", viz_type="radar"
```

## System Prompt

The AI system uses a comprehensive prompt that includes:

- **Football Expertise**: Deep knowledge of player statistics, team performance, and tactical analysis
- **Advanced Metrics Understanding**: xG, xA, progressive passes, pressure metrics, etc.
- **Data Visualization Knowledge**: Appropriate chart types for different analysis scenarios
- **Statistical Analysis**: Correlation analysis, trend identification, performance prediction
- **Tactical Analysis**: Formation analysis, player positioning, team strategies

## Response Format

The system generates structured JSON responses with:

```json
{
  "analysis": "Comprehensive analysis of the query...",
  "insights": ["Key insight 1", "Key insight 2", "Key insight 3"],
  "recommendations": ["Recommendation 1", "Recommendation 2"],
  "visualization_suggestions": {
    "type": "radar",
    "parameters": {"metrics": ["goals", "assists", "xG"]}
  },
  "follow_up_questions": ["Question 1", "Question 2"]
}
```

## Configuration

### Environment Variables

```bash
export GEMINI_API_KEY=your_gemini_api_key_here
```

### Dependencies

- `google-generativeai` - Google Gemini API
- `pandas` - Data manipulation
- `plotly` - Visualization generation
- `numpy` - Numerical operations

## Error Handling

The system includes comprehensive error handling:

- **Query Parsing Errors**: Graceful handling of malformed queries
- **API Errors**: Fallback responses when AI services are unavailable
- **Data Errors**: Robust handling of missing or invalid data
- **Visualization Errors**: Fallback to simpler chart types when complex visualizations fail

## Performance Optimization

- **Confidence Scoring**: Only process queries above confidence thresholds
- **Data Limiting**: Limit context data to prevent API timeouts
- **Caching**: Cache parsed intents for repeated queries
- **Parallel Processing**: Process multiple queries simultaneously when possible

## Testing

The system includes comprehensive testing:

```python
# Test NLP processor
nlp = AdvancedQueryProcessor()
intent = nlp.parse_query("Show me top 10 goal scorers")
assert intent.intent == "player_search"
assert intent.parameters["limit"] == 10

# Test AI engine
ai_engine = EnhancedAIEngineV2()
result = ai_engine.process_query("Compare Messi and Ronaldo")
assert result["success"] == True
```

## Future Enhancements

1. **Multi-language Support**: Support for queries in different languages
2. **Voice Input**: Speech-to-text integration for voice queries
3. **Context Awareness**: Remember previous queries and build context
4. **Learning**: Improve intent recognition based on user feedback
5. **Custom Metrics**: Allow users to define custom football metrics
6. **Real-time Updates**: Live data integration for real-time analysis

## Troubleshooting

### Common Issues

1. **API Key Not Set**: Ensure GEMINI_API_KEY environment variable is set
2. **Low Confidence**: Queries may need to be more specific
3. **No Data Found**: Check if data is loaded in the database
4. **Visualization Errors**: Try simpler chart types or different data

### Debug Mode

Enable debug logging to see detailed processing:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Support

For issues or questions about the Enhanced NLP System:

1. Check the logs for error messages
2. Verify API key configuration
3. Test with example queries
4. Review the system prompt for AI responses
5. Check data availability in the database
