import React from 'react';
import { AlertTriangle, Droplets, TrendingUp } from 'lucide-react';
import './StatsPanel.css';

const StatsPanel = ({ stats, highRiskCount }) => {
  const getLevelCount = (level) => {
    const item = stats?.risk_distribution?.find(r => r.risk_level === level);
    return item ? item.count : 0;
  };

  return (
    <div className="stats-panel">
      <div className="stat-card high-risk">
        <div className="stat-icon">
          <AlertTriangle size={24} />
        </div>
        <div className="stat-content">
          <div className="stat-value">{highRiskCount || getLevelCount('HIGH')}</div>
          <div className="stat-label">High Risk Wards</div>
        </div>
      </div>

      <div className="stat-card medium-risk">
        <div className="stat-icon">
          <TrendingUp size={24} />
        </div>
        <div className="stat-content">
          <div className="stat-value">{getLevelCount('MEDIUM')}</div>
          <div className="stat-label">Medium Risk Wards</div>
        </div>
      </div>

      <div className="stat-card rainfall">
        <div className="stat-icon">
          <Droplets size={24} />
        </div>
        <div className="stat-content">
          <div className="stat-value">
            {stats?.avg_rainfall_7days?.toFixed(1) || '0'}mm
          </div>
          <div className="stat-label">Avg Rainfall (7 days)</div>
        </div>
      </div>
    </div>
  );
};

export default StatsPanel;
