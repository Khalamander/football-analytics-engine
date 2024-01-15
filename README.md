# Football Analytics Engine (FootyBinoculars)

A semi-automated content creation platform that uncovers "hidden truths" in football data, moving beyond surface-level statistics to find narrative-rich, "Moneyball"-style insights.

## Project Vision

To build a custom GUI tool that empowers users to rapidly query, analyze, and visualize complex football data. The tool serves as the engine for a unique football analytics blog or social media page, specializing in creative matchups ("Battle Royales"), predictive analysis, and uncovering undervalued talent.

## Core Features

### 1. Interactive GUI Dashboard
- Intuitive interface for selecting players, teams, and leagues
- Comprehensive checklist/multi-select menu for statistical metrics
- "Matchup" module for direct head-to-head comparisons
- Visualization canvas for charts and data tables

### 2. Custom "Moneyball" Metrics Engine
- Create and save custom-weighted formulas for unique player scores
- Rank entire leagues or position groups based on custom metrics
- Identify outliers and undervalued players instantly

### 3. "Battle Royale" & Narrative Generator
- Structure themed competitions (e.g., "One-Man Army," "Master of Chaos")
- Generate comparative visualizations for head-to-head narratives
- Radar charts and bar charts for matchup analysis

### 4. Natural Language Query Interface
- Advanced search bar accepting plain English questions
- AI-powered backend parsing queries and returning relevant statistics
- Examples: "Who has the most progressive passes in La Liga this season?"

## Technical Architecture

- **Frontend**: Streamlit (Python)
- **Backend**: Python 3.10+ with Pandas
- **Data Layer**: SQLite/PostgreSQL database
- **Intelligence Layer**: Google Gemini API
- **Data Source**: FBref.com (StatsBomb data)

## Development Phases

1. **Phase 1**: Proof of Concept - Manual data analysis and visualization
2. **Phase 2**: Core Tool - Streamlit GUI development
3. **Phase 3**: Automation - Data pipeline and database integration
4. **Phase 4**: Intelligence Layer - Natural language query implementation

## 🚀 Quick Start

### Single Command Startup (Recommended)
```bash
python scripts/start.py
```

This will:
- ✅ Check all dependencies
- ✅ Verify API key setup
- ✅ Start the API server
- ✅ Start the Streamlit app
- ✅ Open in your browser automatically

### Alternative Startup Options
- `python scripts/start_engine.py` - Advanced startup with threading
- `python scripts/start_engine_simple.py` - Simple multiprocessing startup
- `./scripts/start_engine.sh` - Shell script startup (Unix/Mac)

### Manual Setup (If Needed)
1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up your API key (optional but recommended):**
   ```bash
   export GEMINI_API_KEY=your_gemini_api_key_here
   ```

3. **Load data:**
   ```bash
   python src/data/data_pipeline.py
   ```

4. **Start services manually:**
   ```bash
   # Terminal 1: API Server
   python scripts/run_api.py
   
   # Terminal 2: Streamlit App
   python scripts/run_app.py
   ```

### 📚 Detailed Startup Guide
For comprehensive startup instructions, see [docs/guides/CONSOLIDATED_STARTUP_GUIDE.md](docs/guides/CONSOLIDATED_STARTUP_GUIDE.md)

## 📁 Project Structure

```
footybinoculars/
├── src/                    # Source code
│   ├── core/              # API and client modules
│   ├── ai/                # AI and NLP modules
│   ├── visualization/     # Visualization modules
│   ├── data/              # Data processing modules
│   ├── models/            # Database models
│   └── app.py             # Main Streamlit application
├── scripts/               # Utility and startup scripts
├── tests/                 # Test files
├── docs/                  # Documentation
├── config/                # Configuration files
├── notebooks/             # Jupyter notebooks
└── assets/                # Static assets
```

For detailed structure information, see [docs/PROJECT_STRUCTURE.md](docs/PROJECT_STRUCTURE.md).

## Getting Started

See the development plan in `docs/development_plan.md` for detailed implementation steps.

## Requirements

- Python 3.10+
- Streamlit
- Pandas
- SQLite/PostgreSQL
- Google Gemini API key
- BeautifulSoup4
- Requests
- Matplotlib/Seaborn
- Plotly
