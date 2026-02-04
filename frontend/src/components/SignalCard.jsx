import React from 'react';
import { DENSITY_COLORS, CONNECTION_STATUS } from '../config';
import './SignalCard.css';

const SignalCard = ({ signal }) => {
  if (!signal) {
    return (
      <div className="signal-card signal-card-empty">
        <div className="signal-card-header">
          <h3>No Signal Data</h3>
        </div>
      </div>
    );
  }

  const isOnline = signal.status === CONNECTION_STATUS.ONLINE;
  const densityColor = DENSITY_COLORS[signal.density] || '#999';

  return (
    <div className={`signal-card ${!isOnline ? 'signal-card-offline' : ''}`}>
      {/* Header */}
      <div className="signal-card-header">
        <h3>Signal {signal.signalId}</h3>
        <span className={`status-badge ${isOnline ? 'status-online' : 'status-offline'}`}>
          {signal.status}
        </span>
      </div>

      {/* Vehicle Count */}
      <div className="signal-metric">
        <div className="metric-icon">🚗</div>
        <div className="metric-info">
          <div className="metric-label">Vehicle Count</div>
          <div className="metric-value">{signal.vehicleCount || 0}</div>
        </div>
      </div>

      {/* Density */}
      <div className="signal-metric">
        <div 
          className="density-indicator" 
          style={{ backgroundColor: densityColor }}
        />
        <div className="metric-info">
          <div className="metric-label">Traffic Density</div>
          <div className="metric-value" style={{ color: densityColor }}>
            {signal.density}
          </div>
        </div>
      </div>

      {/* Average Speed */}
      {signal.avgSpeed && (
        <div className="signal-metric">
          <div className="metric-icon">⚡</div>
          <div className="metric-info">
            <div className="metric-label">Avg Speed</div>
            <div className="metric-value">{Math.round(signal.avgSpeed)} km/h</div>
          </div>
        </div>
      )}

      {/* Last Update */}
      <div className="signal-footer">
        <small>
          Last update: {new Date(signal.lastUpdate).toLocaleTimeString()}
        </small>
      </div>
    </div>
  );
};

export default SignalCard;
