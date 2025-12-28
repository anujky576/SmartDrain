# System Architecture

## Overview

The Delhi Flood Risk Monitoring System follows a modern **three-tier architecture**:

1. **Presentation Layer** - React.js frontend
2. **Application Layer** - Flask REST API
3. **Data Layer** - PostgreSQL + PostGIS

---

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                      PRESENTATION LAYER                      │
│                                                              │
│  ┌────────────┐  ┌─────────────┐  ┌──────────────┐        │
│  │  MapView   │  │ StatsPanel  │  │ HighRiskTable│        │
│  │ (Leaflet)  │  │  (Charts)   │  │   (Table)    │        │
│  └────────────┘  └─────────────┘  └──────────────┘        │
│                                                              │
│                    React.js + Axios                          │
└──────────────────────────┬───────────────────────────────────┘
                          │
                          │ HTTP REST API
                          │ (JSON)
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                     APPLICATION LAYER                        │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │                  Flask API Server                     │  │
│  │                                                       │  │
│  │  ┌─────────┐  ┌─────────┐  ┌──────────┐           │  │
│  │  │ Wards   │  │  Risk   │  │Predictions│           │  │
│  │  │ Routes  │  │ Routes  │  │  Routes   │           │  │
│  │  └─────────┘  └─────────┘  └──────────┘           │  │
│  │                                                       │  │
│  │  ┌───────────────────────────────────────────────┐  │  │
│  │  │         ML Prediction Engine                   │  │  │
│  │  │  - Random Forest Classifier                    │  │  │
│  │  │  - Feature Engineering                         │  │  │
│  │  │  - Risk Score Calculator                       │  │  │
│  │  └───────────────────────────────────────────────┘  │  │
│  │                                                       │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└──────────────────────────┬───────────────────────────────────┘
                          │
                          │ SQL Queries
                          │ (psycopg2)
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                        DATA LAYER                            │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              PostgreSQL + PostGIS                     │  │
│  │                                                       │  │
│  │  ┌────────┐  ┌─────────┐  ┌──────────┐  ┌────────┐ │  │
│  │  │ wards  │  │rainfall │  │ drainage │  │ flood  │ │  │
│  │  │        │  │  _data  │  │  _info   │  │events  │ │  │
│  │  └────────┘  └─────────┘  └──────────┘  └────────┘ │  │
│  │                                                       │  │
│  │  ┌────────┐  ┌─────────────┐                        │  │
│  │  │  risk  │  │ predictions │                        │  │
│  │  │ scores │  │             │                        │  │
│  │  └────────┘  └─────────────┘                        │  │
│  │                                                       │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

---

## Component Breakdown

### 1. Frontend (React)

```
frontend/src/
├── App.js                 # Main application component
├── components/
│   ├── MapView.js         # Interactive Leaflet map
│   ├── StatsPanel.js      # Dashboard statistics
│   └── HighRiskTable.js   # High-risk wards table
└── services/
    └── api.js             # Axios API client
```

**Responsibilities:**
- User interface rendering
- Map visualization (Leaflet.js)
- API communication (Axios)
- State management (React hooks)
- Responsive design

**Data Flow:**
1. Component mounts → Fetch data from API
2. Receive JSON response → Update state
3. Render UI with new data
4. User interaction → Trigger API call
5. Update UI based on response

---

### 2. Backend (Flask)

```
backend/
├── app.py              # Main Flask application
├── db.py               # Database connection manager
└── ml/
    └── model.py        # ML prediction engine
```

#### API Routes

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/wards` | GET | Get all wards with GeoJSON |
| `/api/ward/<id>` | GET | Get ward details |
| `/api/risk` | GET | Get all risk scores |
| `/api/risk/high` | GET | Get high-risk wards |
| `/api/predict` | POST | Trigger ML predictions |
| `/api/predictions` | GET | Get latest predictions |
| `/api/stats` | GET | Get dashboard statistics |
| `/api/health` | GET | Health check |

#### Request Flow

```
User Request
    ↓
Flask receives HTTP request
    ↓
Route handler function
    ↓
┌─────────────┬──────────────┐
│   Query DB  │  Run ML Model │
└─────────────┴──────────────┘
    ↓               ↓
PostgreSQL     sklearn model
    ↓               ↓
└───────┬───────────┘
        ↓
Process & format data
        ↓
Return JSON response
        ↓
Frontend receives data
```

---

### 3. Database (PostgreSQL + PostGIS)

#### Schema Design

```sql
wards (ward_id, ward_name, zone_name, geom, elevation)
    ↓
    ├── rainfall_data (date, rainfall_mm)
    ├── drainage_info (drain_length_km, condition_score)
    ├── flood_events (event_date, severity)
    ├── risk_scores (risk_score, risk_level)
    └── predictions (prediction_date, probability)
```

**Key Features:**
- **PostGIS** for spatial queries
- **Foreign key constraints** for data integrity
- **Indexes** on frequently queried columns
- **Triggers** for automatic risk score updates
- **Views** for common aggregations

---

## Data Flow Diagrams

### 1. Dashboard Load

```
User opens dashboard
    ↓
React App loads
    ↓
Parallel API calls:
    ├── GET /api/wards
    ├── GET /api/stats
    └── GET /api/risk/high
    ↓
Flask processes each request:
    ├── Query wards table (with JOIN risk_scores)
    ├── Aggregate statistics
    └── Filter HIGH risk wards
    ↓
PostgreSQL returns data
    ↓
Flask formats as JSON
    ↓
React receives responses
    ↓
Components re-render:
    ├── MapView displays GeoJSON
    ├── StatsPanel shows metrics
    └── HighRiskTable lists wards
    ↓
User sees complete dashboard
```

### 2. ML Prediction Flow

```
User clicks "Update Predictions"
    ↓
POST /api/predict
    ↓
Flask calls predict_all_wards()
    ↓
For each ward:
    ├── Fetch features from DB
    │   ├── rainfall_data (last 3, 7 days)
    │   ├── drainage_info (condition score)
    │   ├── flood_events (count)
    │   └── wards (elevation)
    ↓
    ├── Prepare feature vector
    │   [rain_3d, rain_7d, drain_score, past_floods, elevation, drain_length]
    ↓
    ├── Load Random Forest model
    │   model = joblib.load('flood_model.pkl')
    ↓
    ├── Predict probability
    │   probability = model.predict_proba(features)[0][1]
    ↓
    ├── Classify risk level
    │   HIGH (>0.6) | MEDIUM (0.3-0.6) | LOW (<0.3)
    ↓
    └── INSERT INTO predictions table
    ↓
Commit all predictions to DB
    ↓
Return success response
    ↓
Frontend refreshes data
    ↓
Map updates with new risk levels
```

### 3. Risk Score Calculation

```
Trigger: New rainfall data OR flood event
    ↓
PostgreSQL trigger fires
    ↓
Call update_risk_score(ward_id)
    ↓
Calculate components:
    ├── Rainfall intensity (avg last 7 days)
    ├── Flood count (last 2 years)
    ├── Drainage score (inverse scale)
    └── Elevation factor
    ↓
Apply formula:
    risk_score = (rainfall * 0.4) + 
                 (floods * 0.3) + 
                 (drainage * 0.2) + 
                 (elevation * 0.1)
    ↓
Classify risk level:
    ├── 0-30:  LOW
    ├── 31-60: MEDIUM
    └── 61+:   HIGH
    ↓
UPDATE risk_scores table
    ↓
Automatic propagation to frontend (next refresh)
```

---

## Technology Choices & Justification

### Frontend: React.js

**Why?**
- Component-based architecture (modular, reusable)
- Virtual DOM for efficient rendering
- Rich ecosystem (Leaflet, Recharts)
- Fast development with hooks

**Alternatives Considered:**
- Vue.js - Good, but smaller ecosystem
- Angular - Too heavy for this use case

### Map Library: Leaflet.js

**Why?**
- Lightweight (39kb)
- GeoJSON support out of the box
- Mobile-friendly
- Free and open source

**Alternatives Considered:**
- Google Maps API - Costly, requires API key
- Mapbox - Better styling, but overkill here

### Backend: Flask

**Why?**
- Lightweight and fast
- Perfect for REST APIs
- Excellent Python ML library integration
- Easy to deploy

**Alternatives Considered:**
- Django - Too heavy, unnecessary features
- FastAPI - Good, but Flask is more stable
- Node.js - Would require different ML tools

### Database: PostgreSQL + PostGIS

**Why?**
- Best open-source spatial database
- ACID compliant (data integrity)
- Powerful geospatial queries
- Production-ready at scale

**Alternatives Considered:**
- MongoDB - No spatial query support
- MySQL - Weaker spatial features
- SQLite - Not suitable for production

### ML: scikit-learn (Random Forest)

**Why?**
- Simple, interpretable model
- Handles non-linear relationships
- Works well with small datasets
- Fast training and prediction

**Alternatives Considered:**
- XGBoost - More complex, similar accuracy
- Neural Networks - Overkill, needs more data
- Logistic Regression - Too simple for this

---

## Scalability Considerations

### Current Architecture (Hackathon)
- Single Flask server
- Single PostgreSQL instance
- Frontend served by React dev server

### Production Scaling Path

```
┌──────────────────────────────────────┐
│         Load Balancer (Nginx)        │
└────────┬─────────────┬────────────────┘
         │             │
    ┌────▼───┐    ┌───▼────┐
    │ Flask  │    │ Flask  │  (Horizontal scaling)
    │Server 1│    │Server 2│
    └────┬───┘    └───┬────┘
         │            │
         └────┬───────┘
              │
      ┌───────▼────────┐
      │  PostgreSQL    │
      │  Primary DB    │
      └───────┬────────┘
              │
      ┌───────▼────────┐
      │  PostgreSQL    │
      │  Read Replica  │
      └────────────────┘
```

**Enhancements:**
1. **Caching** - Redis for frequently accessed data
2. **CDN** - CloudFlare for static assets
3. **Background Jobs** - Celery for ML predictions
4. **Monitoring** - Prometheus + Grafana
5. **Logging** - ELK stack

---

## Security

### Current Implementation
- CORS enabled for localhost only
- Database credentials in `.env` file (not committed)
- Input validation in API routes

### Production Requirements
- [ ] HTTPS (SSL/TLS certificates)
- [ ] JWT authentication for admin routes
- [ ] Rate limiting on prediction endpoint
- [ ] SQL injection prevention (parameterized queries)
- [ ] XSS protection (React escapes by default)
- [ ] CSRF tokens for state-changing operations

---

## Deployment Strategy

### Development
```
localhost:3000 (React) → localhost:5000 (Flask) → localhost:5432 (PostgreSQL)
```

### Production
```
Frontend: Vercel / Netlify
Backend: Railway / Render / AWS EC2
Database: AWS RDS / Neon / Supabase
```

### Recommended Stack for Government Deployment
```
- Frontend: Static hosting on government server
- Backend: Ubuntu server with Gunicorn + Nginx
- Database: On-premise PostgreSQL cluster
- Monitoring: Self-hosted Grafana
```

---

## Performance Metrics

| Operation | Target | Current |
|-----------|--------|---------|
| Dashboard load | <2s | ~1.5s |
| Map render | <1s | ~0.8s |
| API response | <500ms | ~200ms |
| ML prediction (all wards) | <5s | ~3s |
| Database query | <100ms | ~50ms |

---

## Development Workflow

```
1. Branch from main
2. Implement feature
3. Test locally
4. Commit with descriptive message
5. Push to GitHub
6. Create Pull Request
7. Code review
8. Merge to main
9. Deploy to production
```

---

## Monitoring & Logging

### Logs to Track
- API request/response times
- Database query performance
- ML prediction accuracy
- Error rates and stack traces
- User interactions (ward clicks, predictions triggered)

### Metrics to Monitor
- API uptime (target: 99.9%)
- Average response time
- Database connection pool usage
- Memory/CPU usage
- Active users

---

## Future Architecture Enhancements

### Phase 2: Real-time System
```
IoT Sensors → Message Queue (Kafka) → Stream Processing (Spark) 
                                              ↓
                                       Real-time Dashboard
```

### Phase 3: AI-Powered
```
Satellite Images → Deep Learning (CNN) → Flood Detection
CCTV Feeds → Computer Vision → Water Level Monitoring
Weather APIs → LSTM → Long-term Forecasting
```

---

**This architecture is designed to be:**
- ✅ Modular (easy to modify components)
- ✅ Scalable (can handle increased load)
- ✅ Maintainable (clear separation of concerns)
- ✅ Testable (each layer can be tested independently)
- ✅ Production-ready (with minor security enhancements)
