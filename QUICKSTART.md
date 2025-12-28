# Quick Start Guide

## 🚀 5-Minute Setup

### Step 1: Database Setup (2 minutes)

```bash
# Install PostgreSQL with PostGIS (if not installed)
brew install postgresql postgis

# Start PostgreSQL
brew services start postgresql

# Create database
createdb delhi_flood_db

# Load schema
cd ~/Desktop/Hack4Delhi/backend
psql delhi_flood_db < schema.sql
```

### Step 2: Backend Setup (2 minutes)

```bash
cd ~/Desktop/Hack4Delhi/backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env

# Populate database with sample data
python populate_db.py

# Train ML model (optional - can skip for quick demo)
python ml/model.py

# Start Flask server
python app.py
```

Backend should now be running at `http://localhost:5000`

### Step 3: Frontend Setup (1 minute)

Open a NEW terminal:

```bash
cd ~/Desktop/Hack4Delhi/frontend

# Install dependencies (first time only)
npm install

# Start React app
npm start
```

Frontend will automatically open at `http://localhost:3000`

---

## ✅ Verification

1. **Backend Health Check**:
   ```bash
   curl http://localhost:5000/api/health
   ```
   Should return: `{"status": "healthy", ...}`

2. **View Dashboard**: Open http://localhost:3000
   - You should see an interactive map of Delhi
   - Color-coded wards (Green/Yellow/Red)
   - Statistics cards at the top
   - High-risk wards table on the right

3. **Test Predictions**:
   - Click "Update Predictions" button in the header
   - Map should refresh with new risk scores

---

## 🎯 Demo Flow (For Presentation)

### 1. Show the Dashboard
- Point out the interactive map
- Explain the color coding (Low/Medium/High)
- Hover over different wards

### 2. Explain Risk Scoring
- "We calculate risk using 4 factors:"
  - Rainfall intensity (40%)
  - Past flood events (30%)
  - Drainage condition (20%)
  - Elevation (10%)

### 3. Show High-Risk Wards
- Scroll to the High Risk table
- Point out priority rankings
- Explain drainage condition scores

### 4. Demonstrate Predictions
- Click "Update Predictions"
- Explain: "Our ML model predicts which wards will face flooding in next 48 hours"
- Show the updated map

### 5. Click on a Ward
- Click any ward on the map
- Show popup with details
- Explain what authorities can do with this info

---

## 📊 Sample Data Overview

The `populate_db.py` script creates:

- **20 Delhi wards** across North, South, East, West zones
- **90 days of rainfall data** (higher during monsoon months)
- **50-200 drainage records** per ward
- **3-10 historical flood events** per ward
- **Risk scores** calculated for all wards

---

## 🔧 Common Commands

### Backend

```bash
# Activate virtual environment
cd backend
source venv/bin/activate

# Run Flask server
python app.py

# Populate fresh data
python populate_db.py

# Train ML model
python ml/model.py

# Test database connection
python db.py
```

### Frontend

```bash
cd frontend

# Start development server
npm start

# Build for production
npm run build

# Install new package
npm install <package-name>
```

### Database

```bash
# Connect to database
psql delhi_flood_db

# View tables
\dt

# View wards
SELECT ward_name, zone_name, elevation FROM wards;

# View risk scores
SELECT w.ward_name, r.risk_level, r.risk_score 
FROM wards w 
JOIN risk_scores r ON w.ward_id = r.ward_id 
ORDER BY r.risk_score DESC;

# Exit
\q
```

---

## 🎨 Customization Tips

### Change Colors

Edit `frontend/src/components/MapView.js`:

```javascript
const getRiskColor = (riskLevel) => {
  switch (riskLevel) {
    case 'HIGH':
      return '#YOUR_COLOR'; // Change this
    // ...
  }
};
```

### Add More Wards

Edit `backend/populate_db.py`:

```python
DELHI_WARDS = [
    {"name": "Your Ward", "zone": "Zone", "elevation": 220, "population": 500000},
    # Add more...
]
```

Then run: `python populate_db.py`

### Adjust Risk Formula

Edit `backend/ml/model.py` in the `calculate_risk_scores()` function.

---

## 🐛 Troubleshooting

### "Port 5000 already in use"

```bash
# Kill process on port 5000
lsof -ti:5000 | xargs kill -9

# Or use different port
flask run --port 5001
```

### "Cannot connect to database"

```bash
# Check if PostgreSQL is running
brew services list

# Start PostgreSQL
brew services start postgresql

# Check connection in .env file
cat backend/.env
```

### "Module not found" errors

```bash
# Backend
cd backend
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd frontend
rm -rf node_modules
npm install
```

### Map not showing

1. Check browser console (F12) for errors
2. Verify backend is running: `curl http://localhost:5000/api/wards`
3. Check CORS is enabled in `app.py`

---

## 📱 Mobile Testing

To test on mobile device (same WiFi network):

1. Find your IP address:
   ```bash
   ipconfig getifaddr en0  # macOS
   ```

2. Update frontend:
   ```bash
   cd frontend
   REACT_APP_API_URL=http://YOUR_IP:5000/api npm start
   ```

3. Access from mobile: `http://YOUR_IP:3000`

---

## 🎤 Presentation Tips

### Technical Judges
- Emphasize the **architecture** (separation of concerns)
- Explain **ML model** (Random Forest, features, accuracy)
- Show **code quality** (modular, documented, scalable)

### Government Officials
- Focus on **impact** (proactive response, lives saved)
- Show **usability** (simple interface, actionable insights)
- Demonstrate **real-world application** (Delhi MCD can use this)

### General Audience
- Use **storytelling** ("Imagine it's monsoon season...")
- Highlight **problem** first, then solution
- Show **visual demo** (map is self-explanatory)

---

## ✨ Winning Factors

1. **Complete Solution** - Full-stack, working demo
2. **Real Problem** - Delhi actually faces this issue
3. **Data-Driven** - ML + GIS + Historical data
4. **Scalable** - Can extend to all Indian cities
5. **Government-Ready** - Practical, actionable, deployable

---

**Good luck with your hackathon! 🚀**

Questions? Check the main README or search the code!
