# 🚀 Quick Start Guide - Football Analytics Engine

## ✅ **System is Now Running!**

Both the API server and Streamlit app are now running with sample data loaded into the database.

## 🌐 **Access Points**

- **Streamlit App**: http://localhost:8501
- **API Documentation**: http://localhost:8000/docs
- **API Health Check**: http://localhost:8000/health

## 📊 **What's Available**

### **Sample Data Loaded**
- **20 Players**: Including Haaland, Mbappé, Kane, De Bruyne, etc.
- **4 Teams**: Premier League, La Liga, Bundesliga, Ligue 1
- **1 League**: Sample League (2023-2024)
- **Complete Stats**: Goals, assists, passes, tackles, etc.

### **Features Ready to Use**
- **Player Comparison**: Compare up to 5 players
- **Battle Royale**: Themed competitions
- **Custom Metrics**: Create personalized scoring systems
- **Data Explorer**: Filter and analyze data
- **Real-time API**: All data comes from the database via API

## 🎯 **How to Use**

### **Step 1: Open the App**
1. Go to http://localhost:8501
2. The Streamlit app should load automatically

### **Step 2: Connect to API**
1. In the sidebar, click "🔌 Check API Connection"
2. You should see "✅ API connected successfully!"

### **Step 3: Load Data**
1. Select "🌐 Live Data (API)" as data source
2. Choose "Sample League (2023-2024)" as season
3. Click "📥 Load Live Data"
4. You should see "✅ Loaded 20 player records from API!"

### **Step 4: Explore Features**
1. **Player Comparison**: Select players and compare their stats
2. **Battle Royale**: Create themed competitions
3. **Custom Metrics**: Build your own scoring systems
4. **Data Explorer**: Filter and analyze the data

## 🔧 **Troubleshooting**

### **If API Connection Fails**
- Check if API server is running: http://localhost:8000/health
- Restart API server: `python run_api.py`

### **If No Data Shows**
- Make sure you selected "🌐 Live Data (API)"
- Click "🔌 Check API Connection" first
- Try loading data again

### **If App Doesn't Load**
- Check if Streamlit is running: http://localhost:8501
- Restart Streamlit: `python run_app.py`

## 📈 **Next Steps**

### **For Real Data (Optional)**
If you want to load real data from FBref:
1. Stop the current servers (Ctrl+C)
2. Try: `python src/data_pipeline.py --mode update --league "Big 5 European Leagues"`
3. Restart the servers

### **For Development**
- The sample data is perfect for testing and development
- All features work with the sample data
- You can modify the sample data in `load_sample_data.py`

## 🎉 **You're Ready!**

The Football Analytics Engine is now fully operational with:
- ✅ API server running
- ✅ Streamlit app running  
- ✅ Sample data loaded
- ✅ All features working
- ✅ Real-time data access

**Enjoy exploring football analytics!** ⚽📊
