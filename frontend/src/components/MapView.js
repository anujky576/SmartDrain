import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, GeoJSON, Popup } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import './MapView.css';

// Risk level colors
const getRiskColor = (riskLevel) => {
  switch (riskLevel) {
    case 'HIGH':
      return '#ef4444'; // Red
    case 'MEDIUM':
      return '#f59e0b'; // Orange
    case 'LOW':
      return '#10b981'; // Green
    default:
      return '#9ca3af'; // Gray
  }
};

const MapView = ({ wardsData, onWardClick }) => {
  const [selectedWard, setSelectedWard] = useState(null);

  // Delhi center coordinates
  const delhiCenter = [28.7041, 77.1025];
  const zoomLevel = 10;

  const onEachFeature = (feature, layer) => {
    const { ward_name, zone_name, risk_level, risk_score } = feature.properties;

    layer.on({
      click: () => {
        setSelectedWard(feature);
        if (onWardClick) {
          onWardClick(feature.id);
        }
      },
      mouseover: (e) => {
        const layer = e.target;
        layer.setStyle({
          weight: 3,
          fillOpacity: 0.8,
        });
      },
      mouseout: (e) => {
        const layer = e.target;
        layer.setStyle({
          weight: 2,
          fillOpacity: 0.6,
        });
      },
    });

    // Bind popup
    layer.bindPopup(`
      <div style="font-family: sans-serif;">
        <h3 style="margin: 0 0 8px 0; color: #1f2937;">${ward_name}</h3>
        <p style="margin: 4px 0; color: #6b7280;"><strong>Zone:</strong> ${zone_name}</p>
        <p style="margin: 4px 0;"><strong>Risk Level:</strong> 
          <span style="color: ${getRiskColor(risk_level)}; font-weight: bold;">
            ${risk_level}
          </span>
        </p>
        <p style="margin: 4px 0;"><strong>Risk Score:</strong> ${risk_score.toFixed(1)}</p>
      </div>
    `);
  };

  const style = (feature) => {
    return {
      fillColor: getRiskColor(feature.properties.risk_level),
      weight: 2,
      opacity: 1,
      color: 'white',
      fillOpacity: 0.6,
    };
  };

  if (!wardsData || !wardsData.features || wardsData.features.length === 0) {
    return (
      <div className="map-loading">
        <p>Loading map data...</p>
      </div>
    );
  }

  return (
    <div className="map-container">
      <MapContainer
        center={delhiCenter}
        zoom={zoomLevel}
        style={{ height: '100%', width: '100%' }}
        scrollWheelZoom={true}
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <GeoJSON
          data={wardsData}
          style={style}
          onEachFeature={onEachFeature}
        />
      </MapContainer>

      {/* Legend */}
      <div className="map-legend">
        <h4>Risk Level</h4>
        <div className="legend-item">
          <span className="legend-color" style={{ backgroundColor: '#10b981' }}></span>
          <span>Low</span>
        </div>
        <div className="legend-item">
          <span className="legend-color" style={{ backgroundColor: '#f59e0b' }}></span>
          <span>Medium</span>
        </div>
        <div className="legend-item">
          <span className="legend-color" style={{ backgroundColor: '#ef4444' }}></span>
          <span>High</span>
        </div>
      </div>
    </div>
  );
};

export default MapView;
