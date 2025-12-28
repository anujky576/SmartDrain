# 🌧️ Delhi Flood Risk Monitoring Dashboard

**Hack4Delhi 2025 Submission**

A full-stack web application for mapping water-logging hotspots in Delhi using GIS, historical rainfall data, drainage information, and predictive analytics to support proactive urban planning and monsoon preparedness.

---

## 📋 Table of Contents

- [Problem Statement](#problem-statement)
- [Solution Overview](#solution-overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Getting Started](#getting-started)
- [API Documentation](#api-documentation)
- [ML Model](#ml-model)
- [Screenshots](#screenshots)
- [Future Enhancements](#future-enhancements)

---

## 🎯 Problem Statement

Delhi faces recurring water-logging issues during monsoon season, causing:
- Traffic disruption
- Infrastructure damage
- Public inconvenience

**Challenge**: Design a data-driven solution that:
1. Identifies and maps water-logging hotspots
2. Assesses monsoon preparedness at ward/zone level
3. Provides actionable insights for authorities

---

## 💡 Solution Overview

**Delhi Flood Risk Dashboard** - A monsoon preparedness monitoring platform that:

- 📍 **Maps** water-logging hotspots on an interactive Delhi map
- 🌧️ **Analyzes** historical rainfall + drainage + flood incident data
- 🤖 **Predicts** flood risk levels (Low/Medium/High) per ward
- 🚨 **Prioritizes** high-risk areas for proactive intervention

---

## ✨ Features

### 🗺️ Interactive GIS Map
- Ward-wise color-coded risk visualization
- Click-to-view detailed ward information
- Real-time data updates

### 📊 Risk Scoring System
- Multi-factor risk calculation:
  - Rainfall intensity (40%)
  - Past flood events (30%)
  - Drainage condition (20%)
  - Elevation (10%)
- Automatic categorization: LOW 🟢 | MEDIUM 🟡 | HIGH 🔴

### 🔮 ML-Based Predictions
- Random Forest classifier
- 48-hour flood probability forecasting
- Feature importance analysis

### 📈 Analytics Dashboard
- Real-time statistics
- Ward-level preparedness scores
- High-risk area priority ranking

### 🎯 Authority Panel
- Actionable recommendations
- Drainage maintenance tracking
- Historical trend analysis

---

## 🛠️ Tech Stack

### Frontend
- **React.js** - UI framework
- **Leaflet.js** - Interactive maps
- **Recharts** - Data visualization
- **Axios** - API communication
- **Lucide React** - Icons

### Backend
- **Flask** - REST API server
- **Python 3.9+** - Core backend
- **scikit-learn** - Machine learning
- **pandas/numpy** - Data processing

### Database
- **PostgreSQL** - Primary database
- **PostGIS** - Spatial data extension

### Development
- **Git** - Version control
- **VS Code** - IDE

---

## 🏗️ Architecture

```
┌─────────────┐
│   Browser   │
│  (React)    │
└──────┬──────┘
       │ HTTP/REST
       ▼
┌─────────────┐
│   Flask     │
│   Backend   │
└──────┬──────┘
       │
       ├─────► ┌──────────────┐
       │       │  PostgreSQL  │
       │       │  + PostGIS   │
       │       └──────────────┘
       │
       └─────► ┌──────────────┐
               │  ML Engine   │
               │  (sklearn)   │
               └──────────────┘
```

### Data Flow

1. **User** accesses dashboard via browser
2. **React Frontend** fetches data from Flask API
3. **Flask Backend** processes requests:
   - Queries PostgreSQL for ward/rainfall/drainage data
   - Triggers ML predictions
   - Calculates risk scores
4. **Database** returns aggregated data
5. **Frontend** renders interactive map and analytics

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- Node.js 16+
- PostgreSQL 14+ with PostGIS extension
- Git

### Installation

#### 1️⃣ Clone Repository

```bash
cd ~/Desktop/Hack4Delhi
```

#### 2️⃣ Database Setup

```bash
# Install PostgreSQL and PostGIS (macOS)
brew install postgresql postgis

# Start PostgreSQL
brew services start postgresql

# Create database
createdb delhi_flood_db

# Connect and enable PostGIS
psql delhi_flood_db
```

In psql:
```sql
CREATE EXTENSION postgis;
\q
```

Load schema:
```bash
psql delhi_flood_db < backend/schema.sql
```

#### 3️⃣ Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your database credentials

# Populate database with sample data
python populate_db.py

# Train ML model
python ml/model.py
```

#### 4️⃣ Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Start development server
npm start
```

#### 5️⃣ Start Backend Server

```bash
cd backend
source venv/bin/activate
python app.py
```

### 🎉 Access Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:5000/api

---

## 📡 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### Wards

**GET** `/wards`
- Returns: GeoJSON of all wards with risk levels
- Response:
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "id": 1,
      "properties": {
        "ward_name": "Rohini",
        "zone_name": "North",
        "risk_level": "HIGH",
        "risk_score": 68.5
      },
      "geometry": { ... }
    }
  ]
}
```

**GET** `/ward/<ward_id>`
- Returns: Detailed ward information
- Includes: rainfall history, flood events, predictions

#### Risk Scores

**GET** `/risk`
- Returns: Risk scores for all wards

**GET** `/risk/high`
- Returns: Only HIGH risk wards

#### Predictions

**POST** `/predict`
- Triggers: ML prediction update for all wards
- Response:
```json
{
  "message": "Predictions updated successfully",
  "wards_processed": 20,
  "timestamp": "2025-12-27T10:30:00"
}
```

**GET** `/predictions`
- Returns: Latest predictions for all wards

#### Statistics

**GET** `/stats`
- Returns: Dashboard statistics
```json
{
  "risk_distribution": [
    { "risk_level": "HIGH", "count": 5 },
    { "risk_level": "MEDIUM", "count": 8 },
    { "risk_level": "LOW", "count": 7 }
  ],
  "total_events_this_year": 47,
  "avg_rainfall_7days": 85.3
}
```

---

## 🤖 ML Model

### Algorithm
**Random Forest Classifier** (100 estimators)

### Features
1. `rain_3d` - Rainfall last 3 days (mm)
2. `rain_7d` - Rainfall last 7 days (mm)
3. `drain_score` - Drainage condition (1-5)
4. `past_floods` - Historical flood count
5. `elevation` - Ward elevation (meters)
6. `drain_length` - Total drainage length (km)

### Target
Binary classification: Will ward face water-logging in next 48 hours?

### Risk Score Formula
```
Risk Score = 
  (Rainfall Intensity × 0.4) +
  (Past Flood Events × 0.3) +
  (Drainage Density × 0.2) +
  (Elevation Factor × 0.1)
```

### Classification
- **0-30**: LOW 🟢
- **31-60**: MEDIUM 🟡
- **61-100**: HIGH 🔴

### Model Training

```bash
cd backend
python ml/model.py
```

This will:
1. Fetch training data from database
2. Train Random Forest model
3. Display accuracy and feature importance
4. Save model to `flood_model.pkl`

---

## 📸 Screenshots

### Main Dashboard
![Dashboard](docs/dashboard.png)
*Interactive map with color-coded risk zones*

### Ward Details
![Ward Details](docs/ward-details.png)
*Rainfall trends and flood history*

### High Risk Panel
![High Risk](docs/high-risk-panel.png)
*Priority-ranked action items*

---

## 🎓 Project Structure

```
Hack4Delhi/
│
├── backend/
│   ├── app.py              # Flask API server
│   ├── db.py               # Database connection
│   ├── schema.sql          # Database schema
│   ├── populate_db.py      # Sample data generator
│   ├── requirements.txt    # Python dependencies
│   ├── .env.example        # Environment template
│   └── ml/
│       └── model.py        # ML prediction engine
│
├── frontend/
│   ├── public/
│   │   └── index.html
│   ├── src/
│   │   ├── App.js          # Main application
│   │   ├── App.css
│   │   ├── components/
│   │   │   ├── MapView.js      # Leaflet map
│   │   │   ├── StatsPanel.js   # Statistics cards
│   │   │   └── HighRiskTable.js
│   │   └── services/
│   │       └── api.js      # API client
│   └── package.json
│
├── datasets/              # External datasets
│   ├── delhi_wards.geojson
│   └── rainfall_imd.csv
│
└── README.md
```

---

## 🔮 Future Enhancements

### Short Term
- [ ] Real-time rainfall integration (IMD API)
- [ ] Mobile-responsive design improvements
- [ ] SMS/Email alerts for authorities
- [ ] Export reports (PDF/Excel)

### Medium Term
- [ ] Citizen complaint integration
- [ ] Historical trend visualization
- [ ] Predictive alerts (24-72 hours)
- [ ] Multi-language support (Hindi)

### Long Term
- [ ] IoT sensor integration
- [ ] Deep learning models (LSTM for time series)
- [ ] Satellite imagery analysis
- [ ] Integration with Delhi Traffic Police
- [ ] Real-time CCTV feed analysis

---

## 🏆 Hackathon Pitch (90 seconds)

> **"Delhi floods every monsoon. We can predict and prevent it."**
>
> Our platform combines **GIS mapping**, **historical data**, and **machine learning** to generate **ward-level flood risk predictions**.
>
> **How it works:**
> 1. We analyze 3 factors: rainfall, drainage, and past incidents
> 2. Our ML model predicts flood probability 48 hours ahead
> 3. Authorities see HIGH-risk wards on an interactive map
> 4. They can deploy resources BEFORE water-logging occurs
>
> **Impact:**
> - Proactive response instead of reactive
> - Reduced traffic disruption
> - Better resource allocation
> - Data-driven urban planning
>
> **Built with:** React, Flask, PostgreSQL, and scikit-learn.
>
> **Ready to deploy** and scale across all Indian cities.

---

## 📞 Team & Contact

**Team Name**: [Your Team Name]

**Members**:
- Anuj - Full Stack Developer

**Institution**: [Your College/University]

**Contact**: [Your Email]

---

## 📄 License

This project is open source for educational and government use.

---

## 🙏 Acknowledgments

- Delhi MCD for open data
- IMD for rainfall data
- OpenStreetMap contributors
- Hack4Delhi organizers

---

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL is running
brew services list

# Restart if needed
brew services restart postgresql
```

### Port Already in Use
```bash
# Frontend (3000)
lsof -ti:3000 | xargs kill -9

# Backend (5000)
lsof -ti:5000 | xargs kill -9
```

### PostGIS Extension Missing
```sql
-- In psql
CREATE EXTENSION IF NOT EXISTS postgis;
SELECT postgis_version();
```

---

**Built for Hack4Delhi 2025** 🇮🇳

*Making Delhi flood-resilient through technology*
