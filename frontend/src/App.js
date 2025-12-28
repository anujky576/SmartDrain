import React, { useState, useEffect } from 'react';
import MapView from './components/MapView';
import StatsPanel from './components/StatsPanel';
import HighRiskTable from './components/HighRiskTable';
import { getWards, getStatistics, getHighRiskWards, runPredictions } from './services/api';
import { CloudRain, RefreshCw } from 'lucide-react';
import './App.css';

function App() {
  const [wardsData, setWardsData] = useState(null);
  const [stats, setStats] = useState(null);
  const [highRiskWards, setHighRiskWards] = useState([]);
  const [loading, setLoading] = useState(true);
  const [predicting, setPredicting] = useState(false);
  const [error, setError] = useState(null);

  const loadData = async () => {
    try {
      setLoading(true);
      setError(null);

      // Load wards GeoJSON
      const wardsResponse = await getWards();
      setWardsData(wardsResponse.data);

      // Load statistics
      const statsResponse = await getStatistics();
      setStats(statsResponse.data);

      // Load high risk wards
      const highRiskResponse = await getHighRiskWards();
      setHighRiskWards(highRiskResponse.data);

      setLoading(false);
    } catch (err) {
      console.error('Error loading data:', err);
      setError('Failed to load dashboard data. Make sure the backend server is running.');
      setLoading(false);
    }
  };

  const handleRunPredictions = async () => {
    try {
      setPredicting(true);
      await runPredictions();
      
      // Reload data after predictions
      setTimeout(() => {
        loadData();
        setPredicting(false);
      }, 1000);
    } catch (err) {
      console.error('Error running predictions:', err);
      alert('Failed to run predictions');
      setPredicting(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleWardClick = (wardId) => {
    console.log('Ward clicked:', wardId);
    // You can implement ward details modal here
  };

  if (loading) {
    return (
      <div className="loading-screen">
        <CloudRain size={48} className="loading-icon" />
        <h2>Loading Delhi Flood Dashboard...</h2>
        <p>Please wait while we fetch the latest data</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-screen">
        <h2>⚠️ Error</h2>
        <p>{error}</p>
        <button onClick={loadData} className="retry-button">
          Try Again
        </button>
      </div>
    );
  }

  return (
    <div className="app">
      {/* Header */}
      <header className="app-header">
        <div className="header-content">
          <div className="header-left">
            <CloudRain size={32} className="logo-icon" />
            <div>
              <h1>Delhi Flood Risk Dashboard</h1>
              <p className="subtitle">Monsoon Preparedness Monitoring System</p>
            </div>
          </div>
          <div className="header-actions">
            <button 
              onClick={handleRunPredictions} 
              className="predict-button"
              disabled={predicting}
            >
              <RefreshCw size={18} className={predicting ? 'spinning' : ''} />
              {predicting ? 'Updating...' : 'Update Predictions'}
            </button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="app-main">
        {/* Stats Section */}
        <section className="stats-section">
          <StatsPanel stats={stats} highRiskCount={highRiskWards.length} />
        </section>

        {/* Map and Table Section */}
        <section className="content-grid">
          {/* Map */}
          <div className="map-section">
            <div className="section-card">
              <h2 className="section-title">Ward-wise Risk Map</h2>
              <div className="map-wrapper">
                <MapView 
                  wardsData={wardsData} 
                  onWardClick={handleWardClick}
                />
              </div>
            </div>
          </div>

          {/* High Risk Table */}
          <div className="table-section">
            <HighRiskTable highRiskWards={highRiskWards} />
          </div>
        </section>
      </main>

      {/* Footer */}
      <footer className="app-footer">
        <p>Delhi Flood Monitoring System | Hack4Delhi 2025</p>
        <p className="footer-note">
          Data updated: {new Date().toLocaleString('en-IN')}
        </p>
      </footer>
    </div>
  );
}

export default App;
