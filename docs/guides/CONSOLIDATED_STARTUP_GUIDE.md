# Consolidated Startup Guide

## 🚀 Single Command Startup

The Football Analytics Engine now offers **multiple consolidated startup options** that eliminate the need to run multiple terminal windows. Choose the option that works best for you!

## 📋 Available Startup Scripts

### 1. **Ultimate Startup Script** (Recommended)
```bash
python scripts/start.py
```

**Features:**
- ✅ **Comprehensive Validation**: Checks dependencies, API key, and data
- ✅ **Smart Error Handling**: Provides helpful error messages and solutions
- ✅ **Automatic API Health Check**: Waits for API to be ready before starting Streamlit
- ✅ **Graceful Shutdown**: Clean termination of all services
- ✅ **User-Friendly**: Interactive prompts for missing data

**Best For:** First-time users, production use, maximum reliability

### 2. **Simple Startup Script**
```bash
python scripts/start_engine_simple.py
```

**Features:**
- ✅ **Quick Start**: Minimal validation, fast startup
- ✅ **Multiprocessing**: Uses separate processes for API and Streamlit
- ✅ **Basic Checks**: Validates dependencies and API key
- ✅ **Simple Interface**: Clean, straightforward output

**Best For:** Development, quick testing, experienced users

### 3. **Advanced Startup Script**
```bash
python scripts/start_engine.py
```

**Features:**
- ✅ **Threading**: Uses threads for concurrent execution
- ✅ **API Health Check**: Waits for API readiness
- ✅ **Development Mode**: Auto-reload enabled
- ✅ **Professional Output**: Detailed status messages

**Best For:** Development, debugging, advanced users

### 4. **Shell Script** (Unix/Mac)
```bash
./scripts/start_engine.sh
```

**Features:**
- ✅ **Native Shell**: Uses bash for maximum compatibility
- ✅ **Background Processes**: Runs services in background
- ✅ **Process Management**: Handles process cleanup
- ✅ **Cross-Platform**: Works on Unix, Linux, macOS

**Best For:** Unix/Linux users, shell enthusiasts, automation

## 🎯 Quick Start Guide

### First Time Setup

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set API Key (Optional but Recommended):**
   ```bash
   export GEMINI_API_KEY=your_gemini_api_key_here
   ```

3. **Load Data (Optional):**
   ```bash
   python src/data/data_pipeline.py
   ```

4. **Start the Engine:**
   ```bash
   python scripts/start.py
   ```

### Daily Usage

Once set up, simply run:
```bash
python scripts/start.py
```

The script will:
- ✅ Check everything is ready
- ✅ Start the API server
- ✅ Start the Streamlit app
- ✅ Open in your browser automatically

## 🔧 What Each Script Does

### Ultimate Startup (`start.py`)

```bash
python scripts/start.py
```

**Process:**
1. **Banner Display**: Shows welcome message
2. **Dependency Check**: Validates all required packages
3. **API Key Check**: Verifies GEMINI_API_KEY is set
4. **Data Check**: Confirms database exists
5. **API Startup**: Starts FastAPI server in background
6. **Health Check**: Waits for API to be ready
7. **Streamlit Startup**: Launches Streamlit app
8. **Browser Launch**: Opens automatically in browser

**Error Handling:**
- Missing dependencies → Shows install command
- Missing API key → Warns but continues
- Missing data → Asks if you want to continue
- API failure → Shows error and exits gracefully

### Simple Startup (`start_engine_simple.py`)

```bash
python scripts/start_engine_simple.py
```

**Process:**
1. **Banner Display**: Shows startup message
2. **Dependency Check**: Validates packages
3. **API Key Check**: Warns if missing
4. **API Startup**: Starts in separate process
5. **Streamlit Startup**: Starts immediately
6. **Graceful Shutdown**: Handles Ctrl+C

**Features:**
- Uses multiprocessing for true parallel execution
- Minimal validation for faster startup
- Clean, simple output

### Advanced Startup (`start_engine.py`)

```bash
python scripts/start_engine.py
```

**Process:**
1. **Banner Display**: Shows detailed startup info
2. **Dependency Check**: Validates all packages
3. **API Key Check**: Verifies AI features
4. **API Startup**: Starts in separate thread
5. **Health Check**: Waits for API readiness
6. **Streamlit Startup**: Launches with full features
7. **Process Management**: Handles thread cleanup

**Features:**
- Uses threading for concurrent execution
- API health monitoring
- Development-friendly auto-reload
- Professional status reporting

### Shell Script (`start_engine.sh`)

```bash
./scripts/start_engine.sh
```

**Process:**
1. **Permission Check**: Ensures script is executable
2. **Background API**: Starts API server in background
3. **Streamlit Launch**: Runs Streamlit in foreground
4. **Process Cleanup**: Handles termination signals

**Features:**
- Native shell execution
- Background process management
- Signal handling for clean shutdown
- Cross-platform compatibility

## 🛠️ Troubleshooting

### Common Issues

#### 1. **"Module not found" errors**
```bash
# Solution: Install missing dependencies
pip install -r requirements.txt
```

#### 2. **"API server not found" errors**
```bash
# Solution: Check if API file exists
ls scripts/run_api.py
ls src/core/api.py
```

#### 3. **"Permission denied" for shell script**
```bash
# Solution: Make script executable
chmod +x scripts/start_engine.sh
```

#### 4. **"Port already in use" errors**
```bash
# Solution: Kill existing processes
pkill -f uvicorn
pkill -f streamlit
```

#### 5. **"Database not found" warnings**
```bash
# Solution: Load data first
python src/data/data_pipeline.py
```

### Debug Mode

For detailed debugging, run individual components:

```bash
# Terminal 1: API Server
python scripts/run_api.py

# Terminal 2: Streamlit App
python scripts/run_app.py
```

## 📊 Performance Comparison

| Script | Startup Time | Memory Usage | Error Handling | Best For |
|--------|-------------|--------------|----------------|----------|
| `start.py` | ~10s | Medium | Excellent | Production |
| `start_engine_simple.py` | ~5s | Low | Good | Development |
| `start_engine.py` | ~8s | Medium | Good | Advanced |
| `start_engine.sh` | ~6s | Low | Basic | Unix/Linux |

## 🎯 Recommendations

### For New Users
- **Start with**: `python scripts/start.py`
- **Why**: Comprehensive validation and helpful error messages
- **Fallback**: Use individual `run_api.py` and `run_app.py` if issues

### For Developers
- **Primary**: `python scripts/start_engine.py`
- **Quick testing**: `python scripts/start_engine_simple.py`
- **Why**: Fast startup with development features

### For Production
- **Use**: `python scripts/start.py`
- **Why**: Maximum reliability and error handling
- **Alternative**: `./scripts/start_engine.sh` for automation

### For Unix/Linux Users
- **Preferred**: `./scripts/start_engine.sh`
- **Why**: Native shell execution and process management
- **Fallback**: Any Python script if shell issues

## 🚀 Advanced Usage

### Custom Configuration

You can modify the startup scripts to:
- Change ports (8000 for API, 8501 for Streamlit)
- Add custom validation checks
- Modify startup messages
- Add custom error handling

### Automation

For automated deployment:
```bash
# Add to crontab for auto-start
@reboot cd /path/to/footybinoculars && python scripts/start.py

# Or use systemd service
# Create service file and enable
```

### Docker Integration

The startup scripts work with Docker:
```dockerfile
# In Dockerfile
COPY scripts/ /app/scripts/
WORKDIR /app
CMD ["python", "scripts/start.py"]
```

## 🎉 Success!

With these consolidated startup scripts, you can now:

- ✅ **Start everything with one command**
- ✅ **No more multiple terminal windows**
- ✅ **Automatic error checking and validation**
- ✅ **Professional, user-friendly experience**
- ✅ **Multiple options for different use cases**

**Your Football Analytics Engine is now incredibly easy to use! ⚽📊🤖**

Just run `python scripts/start.py` and you're ready to go!
