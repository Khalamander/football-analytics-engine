# Football Analytics Engine - Setup Guide

## Quick Start

### 1. Install Dependencies
```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### 2. Run the Application
```bash
# Option 1: Use the launcher script
python run_app.py

# Option 2: Run directly with Streamlit
streamlit run src/app.py
```

### 3. Access the Application
- Open your web browser
- Navigate to `http://localhost:8501`
- The application will load with sample data

## Features Available

### ✅ Phase 1 & 2 Complete
- **Interactive Dashboard**: Player comparison, metric selection, visualization
- **Custom Metrics Engine**: Create weighted formulas for unique player scoring
- **Battle Royale System**: Themed competitions (One-Man Army, Master of Chaos, etc.)
- **Comprehensive Visualizations**: Radar charts, bar charts, scatter plots, data tables
- **Data Explorer**: Filter and analyze data by league, position, age

### 🔄 Phase 3 (In Progress)
- Database integration with SQLite/PostgreSQL
- Automated data scraping from FBref
- Data pipeline for regular updates

### 📋 Phase 4 (Planned)
- Natural language query interface
- AI-powered search using Google Gemini API
- Advanced query parsing and SQL generation

## Project Structure

```
footybinoculars/
├── src/                    # Main application code
│   ├── app.py             # Streamlit main application
│   ├── config.py          # Configuration management
│   ├── data_processor.py  # Data loading and processing
│   ├── metrics_engine.py  # Custom metrics system
│   ├── visualizer.py      # Visualization functions
│   └── battle_royale.py   # Battle Royale system
├── notebooks/             # Jupyter notebooks for analysis
├── data/                  # Data storage directory
├── docs/                  # Documentation
├── tests/                 # Test files
├── requirements.txt       # Python dependencies
├── run_app.py            # Application launcher
└── README.md             # Project overview
```

## Configuration

### Environment Variables
Copy `env.example` to `.env` and configure:

```bash
cp env.example .env
```

Key variables:
- `GEMINI_API_KEY`: For natural language queries (Phase 4)
- `DATABASE_URL`: Database connection string
- `SCRAPING_DELAY`: Delay between web scraping requests

### Sample Data
The application comes with built-in sample data featuring:
- 20 top football players
- Multiple leagues (Premier League, La Liga, Bundesliga, Ligue 1)
- Various positions (ST, CM, CB, RB, etc.)
- Comprehensive statistics (goals, assists, passes, tackles, etc.)

## Usage Examples

### Player Comparison
1. Select "📊 Player Comparison" from the navigation
2. Choose players to compare (up to 5)
3. Select metrics of interest
4. Choose visualization type (Radar, Bar, Scatter, Table)
5. Click "Generate Comparison"

### Battle Royale
1. Select "🏆 Battle Royale" from the navigation
2. Choose a theme (e.g., "One-Man Army", "Master of Chaos")
3. Select number of players (4-12)
4. Click "Generate Battle Royale"
5. View rankings and visualizations

### Custom Metrics
1. Select "📈 Custom Metrics" from the navigation
2. View existing metrics or create new ones
3. Set weights for different statistics
4. Calculate rankings and visualizations

### Data Explorer
1. Select "🔍 Data Explorer" from the navigation
2. Apply filters (league, position, age)
3. View filtered data and quick analysis
4. Export results

## Troubleshooting

### Common Issues

**Import Errors**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Check Python version (3.10+ required)

**Port Already in Use**
- Change port in `run_app.py` or use: `streamlit run src/app.py --server.port 8502`

**Data Loading Issues**
- Check file format (CSV required)
- Ensure required columns: player_name, position, league

**Visualization Errors**
- Verify selected metrics exist in data
- Check for missing or invalid data values

### Getting Help
- Check the development plan in `docs/development_plan.md`
- Review the Jupyter notebook in `notebooks/` for examples
- Check the project specifications for detailed requirements

## Next Steps

### For Development
1. **Phase 3**: Implement database integration and data scraping
2. **Phase 4**: Add natural language query capabilities
3. **Testing**: Add comprehensive test suite
4. **Deployment**: Prepare for production deployment

### For Users
1. **Data Upload**: Upload your own CSV files with football data
2. **Custom Metrics**: Create personalized scoring systems
3. **Battle Royales**: Organize themed competitions
4. **Analysis**: Use the tool for content creation and insights

## Contributing

This project follows the 4-phase development approach outlined in the project specifications. Each phase builds upon the previous one, ensuring a solid foundation for the Football Analytics Engine.

For detailed development information, see `docs/development_plan.md`.
