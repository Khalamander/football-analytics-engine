# Football Analytics Engine - Project Structure

## 📁 Directory Organization

```
footybinoculars/
├── 📁 src/                          # Source code
│   ├── 📁 core/                     # Core API and client modules
│   │   ├── __init__.py
│   │   ├── api.py                   # FastAPI application
│   │   └── api_client.py            # API client for Streamlit
│   ├── 📁 ai/                       # AI and NLP modules
│   │   ├── __init__.py
│   │   ├── ai_engine.py             # Basic AI engine
│   │   ├── enhanced_ai_engine.py   # Enhanced AI engine
│   │   ├── enhanced_ai_engine_v2.py # Advanced AI engine
│   │   ├── nlp_backend.py           # Basic NLP backend
│   │   └── advanced_nlp_backend.py  # Advanced NLP backend
│   ├── 📁 visualization/            # Visualization modules
│   │   ├── __init__.py
│   │   ├── visualizer.py            # Basic visualizer
│   │   └── advanced_visualizer.py   # Advanced visualizer
│   ├── 📁 data/                     # Data processing modules
│   │   ├── __init__.py
│   │   ├── data_scraper.py          # FBref data scraper
│   │   ├── data_pipeline.py         # Data pipeline
│   │   └── data_processor.py        # Data processor
│   ├── 📁 models/                   # Database models
│   │   ├── __init__.py
│   │   └── database.py              # Database models and setup
│   ├── app.py                       # Main Streamlit application
│   ├── config.py                    # Configuration
│   ├── metrics_engine.py            # Custom metrics engine
│   └── battle_royale.py             # Battle Royale system
├── 📁 scripts/                      # Utility scripts
│   ├── start.py                     # Ultimate startup script
│   ├── start_engine.py              # Advanced startup script
│   ├── start_engine_simple.py       # Simple startup script
│   ├── start_engine.sh              # Shell startup script
│   ├── run_api.py                   # API server runner
│   ├── run_app.py                   # Streamlit app runner
│   └── load_sample_data.py          # Sample data loader
├── 📁 tests/                        # Test files
│   ├── 📁 unit/                     # Unit tests
│   ├── 📁 integration/              # Integration tests
│   ├── test_app.py                  # App tests
│   ├── test_integration.py          # Integration tests
│   ├── test_leagues.py              # League tests
│   └── test_phase3.py               # Phase 3 tests
├── 📁 docs/                         # Documentation
│   ├── 📁 guides/                   # User guides
│   │   ├── STARTUP_GUIDE.md
│   │   ├── ENHANCED_FEATURES_GUIDE.md
│   │   ├── ENHANCED_NLP_GUIDE.md
│   │   ├── API_INTEGRATION_GUIDE.md
│   │   ├── QUICK_START_GUIDE.md
│   │   ├── PHASE3_GUIDE.md
│   │   └── PHASE4_GUIDE.md
│   ├── 📁 phases/                   # Phase documentation
│   │   └── PHASE3_COMPLETE.md
│   ├── development_plan.md           # Development plan
│   ├── PROJECT_COMPLETE.md          # Project completion
│   ├── PROJECT_STATUS.md            # Project status
│   ├── SETUP.md                     # Setup guide
│   └── PROJECT_STRUCTURE.md         # This file
├── 📁 config/                       # Configuration files
│   └── env.example                  # Environment variables example
├── 📁 logs/                         # Log files
├── 📁 notebooks/                    # Jupyter notebooks
│   └── 01_data_analysis_prototype.ipynb
├── 📁 assets/                       # Static assets
│   ├── 📁 images/                   # Images
│   └── 📁 data/                     # Data files
├── 📁 data/                         # Data directory (gitignored)
├── README.md                        # Main README
├── requirements.txt                 # Python dependencies
├── .gitignore                       # Git ignore rules
└── football_analytics.db           # SQLite database (gitignored)
```

## 🏗️ Architecture Overview

### Core Modules (`src/core/`)
- **API Server**: FastAPI application with REST endpoints
- **API Client**: Client library for Streamlit app to communicate with API

### AI Modules (`src/ai/`)
- **AI Engines**: Multiple AI engines with increasing sophistication
- **NLP Backend**: Natural language processing for query understanding

### Visualization Modules (`src/visualization/`)
- **Basic Visualizer**: Standard charts and graphs
- **Advanced Visualizer**: Cutting-edge visualization techniques

### Data Modules (`src/data/`)
- **Data Scraper**: FBref.com data extraction
- **Data Pipeline**: Automated data processing workflow
- **Data Processor**: Data cleaning and transformation

### Models (`src/models/`)
- **Database Models**: SQLAlchemy models for data persistence

## 🚀 Startup Scripts (`scripts/`)

### Primary Scripts
- **`start.py`**: Ultimate startup script with full validation
- **`start_engine.py`**: Advanced startup with threading
- **`start_engine_simple.py`**: Simple multiprocessing startup
- **`start_engine.sh`**: Shell script for Unix/Mac systems

### Runner Scripts
- **`run_api.py`**: Starts FastAPI server
- **`run_app.py`**: Starts Streamlit application

## 📚 Documentation (`docs/`)

### User Guides (`docs/guides/`)
- Comprehensive guides for different aspects of the system
- Setup, features, NLP, API integration, and startup guides

### Phase Documentation (`docs/phases/`)
- Development phase completion and status documentation

## 🧪 Testing (`tests/`)

### Test Organization
- **Unit Tests**: Individual component testing
- **Integration Tests**: End-to-end system testing
- **Specific Tests**: Targeted testing for different features

## ⚙️ Configuration (`config/`)

### Environment Setup
- **`env.example`**: Template for environment variables
- **`.env`**: Local environment configuration (gitignored)

## 📊 Data Management

### Data Storage
- **`data/`**: Local data files (gitignored)
- **`football_analytics.db`**: SQLite database (gitignored)
- **`logs/`**: Application logs (gitignored)

### Assets
- **`assets/images/`**: Static images and graphics
- **`assets/data/`**: Reference data files

## 🔧 Development Workflow

### Quick Start
```bash
# Single command startup
python scripts/start.py

# Or use specific startup script
python scripts/start_engine_simple.py
```

### Development Mode
```bash
# Terminal 1: API Server
python scripts/run_api.py

# Terminal 2: Streamlit App
python scripts/run_app.py
```

### Testing
```bash
# Run all tests
python -m pytest tests/

# Run specific test categories
python -m pytest tests/unit/
python -m pytest tests/integration/
```

## 📋 Best Practices

### Code Organization
- **Modular Design**: Each module has a specific responsibility
- **Clear Interfaces**: Well-defined APIs between modules
- **Separation of Concerns**: UI, business logic, and data layers separated

### Documentation
- **Comprehensive Guides**: Detailed documentation for all features
- **Code Comments**: Inline documentation for complex logic
- **README**: Clear setup and usage instructions

### Testing
- **Unit Tests**: Test individual components
- **Integration Tests**: Test system interactions
- **Documentation Tests**: Ensure examples work

### Version Control
- **Clean History**: Meaningful commit messages
- **Branch Strategy**: Feature branches for development
- **Gitignore**: Proper exclusion of sensitive and generated files

## 🎯 Future Enhancements

### Planned Improvements
- **Docker Support**: Containerized deployment
- **CI/CD Pipeline**: Automated testing and deployment
- **API Documentation**: Interactive API documentation
- **Performance Monitoring**: Application performance tracking
- **User Management**: Multi-user support and authentication

### Scalability Considerations
- **Database Migration**: PostgreSQL for production
- **Caching Layer**: Redis for performance optimization
- **Load Balancing**: Multiple API server instances
- **Microservices**: Service decomposition for scalability
