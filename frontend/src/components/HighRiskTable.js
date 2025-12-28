import React from 'react';
import './HighRiskTable.css';

const HighRiskTable = ({ highRiskWards }) => {
  if (!highRiskWards || highRiskWards.length === 0) {
    return (
      <div className="high-risk-table">
        <h3>High Risk Wards</h3>
        <p className="no-data">No high-risk wards at this time.</p>
      </div>
    );
  }

  const getPriorityLabel = (score) => {
    if (score >= 80) return { label: 'CRITICAL', class: 'critical' };
    if (score >= 70) return { label: 'URGENT', class: 'urgent' };
    return { label: 'HIGH', class: 'high' };
  };

  return (
    <div className="high-risk-table">
      <h3>High Risk Wards - Action Required</h3>
      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>Ward Name</th>
              <th>Zone</th>
              <th>Risk Score</th>
              <th>Drainage</th>
              <th>Priority</th>
            </tr>
          </thead>
          <tbody>
            {highRiskWards.map((ward, index) => {
              const priority = getPriorityLabel(ward.risk_score);
              return (
                <tr key={index}>
                  <td className="ward-name">{ward.ward_name}</td>
                  <td>{ward.zone_name}</td>
                  <td>
                    <span className="risk-score">{ward.risk_score.toFixed(1)}</span>
                  </td>
                  <td>
                    <span className={`drain-status status-${ward.drain_condition_score || 3}`}>
                      {ward.drain_condition_score 
                        ? ['Very Poor', 'Poor', 'Fair', 'Good', 'Excellent'][ward.drain_condition_score - 1]
                        : 'N/A'}
                    </span>
                  </td>
                  <td>
                    <span className={`priority-badge ${priority.class}`}>
                      {priority.label}
                    </span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default HighRiskTable;
