import React from 'react';
import { API_BASE_URL } from '../config';
import apiService from '../services/apiService';
import './ParserMonitor.css';

function ParserMonitor({ systemState }) {
  const [refreshTick, setRefreshTick] = React.useState(Date.now());
  const greenWaveTimer = systemState.greenWaveTimer;
  const [triggerLoading, setTriggerLoading] = React.useState(false);
  const [triggerMessage, setTriggerMessage] = React.useState('');

  React.useEffect(() => {
    const interval = setInterval(() => setRefreshTick(Date.now()), 1000);
    return () => clearInterval(interval);
  }, []);

  const handleTriggerARelease = async () => {
    setTriggerLoading(true);
    setTriggerMessage('');
    try {
      const response = await apiService.triggerARelease();
      if (response.success) {
        const etaSummary = (response.targets || [])
          .map((t) => `${t.signalId}:${t.etaSeconds}s`)
          .join('  ');
        setTriggerMessage(`Triggered A GREEN. ETAs -> ${etaSummary}`);
      } else {
        setTriggerMessage(response.error || 'Unable to trigger release');
      }
    } catch (error) {
      const message = error?.response?.data?.error || error.message || 'Unable to trigger release';
      setTriggerMessage(message);
    } finally {
      setTriggerLoading(false);
    }
  };

  const bTimer = greenWaveTimer?.targets?.find((t) => t.signalId === 'B');
  const cTimer = greenWaveTimer?.targets?.find((t) => t.signalId === 'C');

  return (
    <section className="parser-monitor">
      <div className="parser-video-panel">
        <h2>Parsed Traffic Frames</h2>
        <div className="parsed-preview-grid">
          <div className="parsed-preview-card">
            <h3>Signal A Parsed Frame</h3>
            <img
              src={`${API_BASE_URL}/media/parsed/A.jpg?t=${refreshTick}`}
              alt="Signal A parsed output"
            />
          </div>
          <div className="parsed-preview-card">
            <h3>Signal B Parsed Frame</h3>
            <img
              src={`${API_BASE_URL}/media/parsed/B.jpg?t=${refreshTick}`}
              alt="Signal B parsed output"
            />
          </div>
          <div className="parsed-preview-card">
            <h3>Signal C Parsed Frame</h3>
            <img
              src={`${API_BASE_URL}/media/parsed/C.jpg?t=${refreshTick}`}
              alt="Signal C parsed output"
            />
          </div>
        </div>
      </div>

      <div className="parser-data-panel">
        <h2>Live Parsed Output</h2>
        <div className="parser-metrics">
          <div className="metric-card">
            <span>Strategy</span>
            <strong>{systemState.currentStrategy || 'N/A'}</strong>
          </div>
          <div className="metric-card">
            <span>Online Signals</span>
            <strong>{systemState.onlineSignals}/{systemState.totalSignals}</strong>
          </div>
          <div className="metric-card metric-card-wide">
            <span>Junction B Green Timer</span>
            <strong>
              {bTimer
                ? `${bTimer.remainingSeconds}s (from ${greenWaveTimer.sourceSignal} release)`
                : 'Waiting for Junction A GREEN release event'}
            </strong>
          </div>
          <div className="metric-card metric-card-wide">
            <span>Junction C Green Timer</span>
            <strong>
              {cTimer
                ? `${cTimer.remainingSeconds}s (from ${greenWaveTimer.sourceSignal} release)`
                : 'Waiting for Junction A GREEN release event'}
            </strong>
            <button
              className="trigger-a-btn"
              onClick={handleTriggerARelease}
              disabled={triggerLoading}
            >
              {triggerLoading ? 'Triggering...' : 'Trigger Junction A GREEN'}
            </button>
            {triggerMessage && <div className="trigger-msg">{triggerMessage}</div>}
          </div>
        </div>

        <div className="parser-signals-list">
          {systemState.signals.length === 0 && (
            <div className="signal-row empty">Waiting for signal data...</div>
          )}
          {systemState.signals.map((signal) => (
            <div className="signal-row" key={signal.signalId}>
              <div className="signal-id">Signal {signal.signalId}</div>
              <div className={`density-chip density-${(signal.density || 'LOW').toLowerCase()}`}>
                {signal.density}
              </div>
              <div className="vehicle-count">{signal.vehicleCount} vehicles</div>
            </div>
          ))}
        </div>

        <div className="decision-box">
          <h3>Decision Reason</h3>
          <p>{systemState.decision?.reason || 'No decision yet'}</p>
        </div>
      </div>
    </section>
  );
}

export default ParserMonitor;
