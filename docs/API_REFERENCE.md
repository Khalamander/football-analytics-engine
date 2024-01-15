# Football Analytics Engine - API Reference

## Overview

The Football Analytics Engine provides a comprehensive REST API for football data analysis, AI-powered insights, and visualization generation.

## Base URL

```
http://localhost:8000
```

## Authentication

Currently, the API does not require authentication. For production deployments, consider implementing API key authentication.

## Endpoints

### 1. Health Check

#### GET /health

Check if the API server is running.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00Z",
  "version": "2.0.0"
}
```

### 2. Player Statistics

#### GET /stats/players

Get player statistics with optional filtering.

**Query Parameters:**
- `league_id` (integer, optional): Filter by league ID
- `team_id` (integer, optional): Filter by team ID
- `position` (string, optional): Filter by position
- `min_age` (integer, optional): Minimum age filter
- `max_age` (integer, optional): Maximum age filter
- `min_goals` (integer, optional): Minimum goals filter
- `min_assists` (integer, optional): Minimum assists filter
- `min_minutes` (integer, optional): Minimum minutes played filter
- `limit` (integer, optional): Maximum number of results (default: 100)

**Example Request:**
```
GET /stats/players?league_id=3&position=Forward&min_goals=10&limit=20
```

**Response:**
```json
[
  {
    "player_id": 1,
    "player_name": "Erling Haaland",
    "age": 23,
    "position": "Forward",
    "team_name": "Manchester City",
    "league_name": "Premier League",
    "season": "2023-24",
    "matches_played": 35,
    "minutes_played": 2800,
    "goals": 27,
    "assists": 5,
    "shots": 95,
    "shots_on_target": 45,
    "xG": 25.2,
    "xA": 4.8,
    "passes_completed": 1200,
    "pass_accuracy": 85.5,
    "progressive_passes": 180,
    "key_passes": 45,
    "tackles": 12,
    "interceptions": 8,
    "dribbles_attempted": 85,
    "dribbles_completed": 60,
    "dribble_success_rate": 70.6,
    "duels_won": 120,
    "aerial_duels_won": 45
  }
]
```

### 3. AI Query Processing

#### POST /ai/query

Process natural language queries using AI.

**Request Body:**
```json
{
  "query": "Who are the top 5 goal scorers in the Premier League?",
  "include_visualization": true,
  "max_results": 10
}
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "player_name": "Erling Haaland",
      "goals": 27,
      "team_name": "Manchester City"
    }
  ],
  "analysis": {
    "analysis": "Erling Haaland leads the Premier League with 27 goals...",
    "insights": [
      "Haaland has the highest goal conversion rate",
      "Manchester City dominates the scoring charts"
    ],
    "recommendations": [
      "Consider Haaland for fantasy football",
      "Monitor his performance for betting markets"
    ],
    "visualization_suggestions": {
      "type": "bar_chart",
      "parameters": {
        "x_axis": "player_name",
        "y_axis": "goals",
        "title": "Top Premier League Goal Scorers"
      }
    }
  },
  "visualization": "<plotly_json>",
  "data_quality": {
    "data_quality_score": 85.5,
    "total_players": 500,
    "players_with_stats": 450
  }
}
```

### 4. Data Quality

#### GET /data/quality

Get data quality metrics.

**Response:**
```json
{
  "data_quality_score": 85.5,
  "total_players": 500,
  "players_with_stats": 450,
  "stats_completeness": {
    "goals": {
      "non_zero_count": 400,
      "percentage": 88.9
    },
    "assists": {
      "non_zero_count": 380,
      "percentage": 84.4
    },
    "xG": {
      "non_zero_count": 350,
      "percentage": 77.8
    }
  }
}
```

### 5. Visualization

#### POST /visualize

Create custom visualizations.

**Request Body:**
```json
{
  "chart_type": "bar_chart",
  "data": [
    {
      "player_name": "Erling Haaland",
      "goals": 27
    }
  ],
  "parameters": {
    "x_axis": "player_name",
    "y_axis": "goals",
    "title": "Top Goal Scorers"
  }
}
```

**Response:**
```json
{
  "success": true,
  "visualization": "<plotly_json>",
  "chart_type": "bar_chart"
}
```

## Error Responses

### 400 Bad Request
```json
{
  "error": "Invalid request parameters",
  "details": "league_id must be a positive integer"
}
```

### 404 Not Found
```json
{
  "error": "Resource not found",
  "details": "No players found matching the criteria"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error",
  "details": "Database connection failed"
}
```

## Rate Limiting

- **Default**: 100 requests per minute per IP
- **AI Queries**: 10 requests per minute per IP
- **Visualization**: 50 requests per minute per IP

## Data Formats

### Supported Chart Types
- `bar_chart`: Bar charts for categorical data
- `scatter_plot`: Scatter plots for correlations
- `line_chart`: Line charts for trends
- `pie_chart`: Pie charts for proportions
- `heatmap`: Heatmaps for correlation matrices
- `radar_chart`: Radar charts for multi-dimensional data
- `histogram`: Histograms for distributions
- `box_plot`: Box plots for statistical summaries
- `bubble_chart`: Bubble charts for three-dimensional data

### League IDs
- `3`: Premier League
- `4`: La Liga
- `5`: Bundesliga
- `6`: Serie A
- `7`: Ligue 1

### Position Codes
- `Forward`: Forwards and strikers
- `Midfielder`: Central and wide midfielders
- `Defender`: Center-backs and full-backs
- `Goalkeeper`: Goalkeepers

## Examples

### Get Top Scorers
```bash
curl "http://localhost:8000/stats/players?league_id=3&min_goals=10&limit=10" \
  -H "Accept: application/json"
```

### AI Query
```bash
curl -X POST "http://localhost:8000/ai/query" \
  -H "Content-Type: application/json" \
  -d '{"query": "Who are the best young midfielders under 25?"}'
```

### Create Visualization
```bash
curl -X POST "http://localhost:8000/visualize" \
  -H "Content-Type: application/json" \
  -d '{
    "chart_type": "scatter_plot",
    "data": [{"x": 10, "y": 5, "name": "Player 1"}],
    "parameters": {"x_axis": "x", "y_axis": "y"}
  }'
```

## SDK Examples

### Python
```python
import requests

# Get player statistics
response = requests.get(
    "http://localhost:8000/stats/players",
    params={"league_id": 3, "min_goals": 10}
)
players = response.json()

# AI query
response = requests.post(
    "http://localhost:8000/ai/query",
    json={"query": "Who are the top goal scorers?"}
)
result = response.json()
```

### JavaScript
```javascript
// Get player statistics
const response = await fetch(
  'http://localhost:8000/stats/players?league_id=3&min_goals=10'
);
const players = await response.json();

// AI query
const aiResponse = await fetch('http://localhost:8000/ai/query', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ query: 'Who are the top goal scorers?' })
});
const result = await aiResponse.json();
```

## Changelog

### Version 2.0.0
- Added AI-powered query processing
- Implemented automatic visualization generation
- Enhanced data quality monitoring
- Added comprehensive error handling
- Improved performance with caching

### Version 1.0.0
- Initial release
- Basic player statistics API
- Manual visualization creation
- SQLite database support
