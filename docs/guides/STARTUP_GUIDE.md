# Football Analytics Engine - Startup Guide

## 🚀 Quick Start (Single Command)

You now have **3 different ways** to start the entire Football Analytics Engine with a single command!

### Option 1: Python Script (Recommended)
```bash
python start_engine.py
```

### Option 2: Simple Python Script
```bash
python start_engine_simple.py
```

### Option 3: Shell Script
```bash
./start_engine.sh
```

## 📋 What Each Script Does

All scripts will:
1. ✅ **Start the FastAPI server** (http://localhost:8000)
2. ✅ **Start the Streamlit app** (http://localhost:8501)
3. ✅ **Check dependencies** and API key
4. ✅ **Handle graceful shutdown** with Ctrl+C
5. ✅ **Show helpful status messages**

## 🔧 Prerequisites

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Set API Key (Optional but Recommended)
```bash
export GEMINI_API_KEY=your_gemini_api_key_here
```

### 3. Load Data (First Time Only)
```bash
python data_pipeline.py
```

## 🎯 Usage Examples

### Basic Startup
```bash
# Start everything
python start_engine.py

# The app will be available at:
# - Streamlit: http://localhost:8501
# - API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

### With API Key
```bash
# Set API key and start
export GEMINI_API_KEY=your_gemini_api_key_here
python start_engine.py
```

### Shell Script (Unix/Mac)
```bash
# Make executable (first time only)
chmod +x start_engine.sh

# Start everything
./start_engine.sh
```

## 🛑 Stopping the Engine

Press **Ctrl+C** in the terminal to stop all services gracefully.

## 🔍 Troubleshooting

### Port Already in Use
If you get "Port already in use" errors:
```bash
# Kill existing processes
pkill -f "run_api.py"
pkill -f "run_app.py"
pkill -f "streamlit"

# Or use different ports
STREAMLIT_PORT=8502 python start_engine.py
```

### API Key Issues
```bash
# Check if API key is set
echo $GEMINI_API_KEY

# Set API key
export GEMINI_API_KEY=your_key_here

# Or add to your shell profile
echo 'export GEMINI_API_KEY=your_key_here' >> ~/.bashrc
source ~/.bashrc
```

### Dependencies Missing
```bash
# Install all dependencies
pip install -r requirements.txt

# Or install individually
pip install streamlit fastapi uvicorn pandas plotly google-generativeai
```

## 📊 What You'll See

When you start the engine, you'll see:

```
============================================================
⚽ FOOTBALL ANALYTICS ENGINE - CONSOLIDATED STARTUP ⚽
============================================================
🚀 Starting all services...
📊 API Server: http://localhost:8000
🌐 Streamlit App: http://localhost:8501
📚 API Docs: http://localhost:8000/docs
============================================================
✅ GEMINI_API_KEY found - AI features enabled
🔧 Starting API server...
⏳ Waiting for API server to be ready...
✅ API server is ready!
🌐 Starting Streamlit app...
```

## 🎉 Success!

Once started, you can:
- **Open your browser** to http://localhost:8501
- **Use the AI Query Engine** for natural language queries
- **Explore advanced visualizations** with real football data
- **Access API documentation** at http://localhost:8000/docs

## 🔄 Development Mode

For development, you can still run services separately:

```bash
# Terminal 1: API Server
python run_api.py

# Terminal 2: Streamlit App
python run_app.py
```

## 📝 Notes

- **First startup** may take longer as it loads data
- **API server** must be running for the Streamlit app to work
- **AI features** require a valid GEMINI_API_KEY
- **Data loading** is done automatically on first run

## 🆘 Need Help?

If you encounter issues:
1. Check the troubleshooting section above
2. Ensure all dependencies are installed
3. Verify your API key is set correctly
4. Check that ports 8000 and 8501 are available
5. Look at the console output for error messages

---

**🎉 Enjoy your Football Analytics Engine! ⚽📊🤖**
