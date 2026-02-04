import React from 'react';
import './SystemStatus.css';

const SystemStatus = ({ systemMode, currentStrategy, totalSignals, onlineSignals, decision }) => {
  return (
    <div className="system-status">
      <div className="status-header">
        <h2>🎛️ System Status</h2>
        <div className="connection-indicator">
          <span className="pulse-dot"></span>
          <span>Live</span>
        </div>
      </div>

      <div className="status-grid">
        {/* System Mode */}
        <div className="status-item">
          <div className="status-label">System Mode</div>
          <div className={`status-value mode-${systemMode?.toLowerCase()}`}>
            {systemMode || 'N/A'}
          </div>
        </div>

        {/* Current Strategy */}
        <div className="status-item">
          <div className="status-label">Active Strategy</div>
          <div className={`status-value strategy-${currentStrategy?.toLowerCase()}`}>
            {currentStrategy || 'N/A'}
          </div>
        </div>

        {/* Signals Status */}
        <div className="status-item">
          <div className="status-label">Signal Status</div>
          <div className="status-value">
            <span className="status-fraction">
              {onlineSignals}/{totalSignals}
            </span>
            <span className="status-subtext"> online</span>
          </div>
        </div>
      </div>

      {/* Decision Explanation */}
      {decision && decision.reason && (
        <div className="decision-box">
          <div className="decision-header">
            <span className="decision-icon">💡</span>
            <strong>Decision Logic</strong>
          </div>
          <p className="decision-reason">{decision.reason}</p>
          {decision.confidence && (
            <div className="confidence-badge">
              Confidence: <strong>{decision.confidence.toUpperCase()}</strong>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default SystemStatus;
