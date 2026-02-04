/**
 * Signal State Management
 * Maintains live state of all connected traffic signals
 */

const { CONNECTION_STATUS } = require('../config/constants');

class SignalStateManager {
  constructor() {
    // Live state of all signals
    this.signals = new Map();
    
    // System-wide state
    this.systemMode = 'AUTOMATIC';
    this.currentStrategy = 'ADAPTIVE';
    
    // History (limited to last N records per signal)
    this.historyLimit = 100;
    this.history = new Map();
  }

  /**
   * Register a new signal or update existing one
   */
  updateSignal(signalId, data) {
    const now = Date.now();
    
    const signalData = {
      signalId,
      vehicleCount: data.vehicleCount || 0,
      density: data.density || 'LOW',
      avgSpeed: data.avgSpeed || null,
      lastUpdate: now,
      status: CONNECTION_STATUS.ONLINE,
      ...data
    };

    this.signals.set(signalId, signalData);
    this._addToHistory(signalId, signalData);

    return signalData;
  }

  /**
   * Get current state of a specific signal
   */
  getSignal(signalId) {
    return this.signals.get(signalId);
  }

  /**
   * Get all signals
   */
  getAllSignals() {
    return Array.from(this.signals.values());
  }

  /**
   * Get online signals only
   */
  getOnlineSignals() {
    return this.getAllSignals().filter(
      signal => signal.status === CONNECTION_STATUS.ONLINE
    );
  }

  /**
   * Mark signal as offline
   */
  markOffline(signalId) {
    const signal = this.signals.get(signalId);
    if (signal) {
      signal.status = CONNECTION_STATUS.OFFLINE;
      this.signals.set(signalId, signal);
    }
  }

  /**
   * Remove signal completely
   */
  removeSignal(signalId) {
    this.signals.delete(signalId);
  }

  /**
   * Check for stale signals (no updates for timeout period)
   */
  checkStaleSignals(timeoutMs = 5000) {
    const now = Date.now();
    const staleSignals = [];

    this.signals.forEach((signal, signalId) => {
      if (now - signal.lastUpdate > timeoutMs) {
        this.markOffline(signalId);
        staleSignals.push(signalId);
      }
    });

    return staleSignals;
  }

  /**
   * Get system mode
   */
  getSystemMode() {
    return this.systemMode;
  }

  /**
   * Set system mode
   */
  setSystemMode(mode) {
    this.systemMode = mode;
  }

  /**
   * Get current strategy
   */
  getCurrentStrategy() {
    return this.currentStrategy;
  }

  /**
   * Set current strategy
   */
  setCurrentStrategy(strategy) {
    this.currentStrategy = strategy;
  }

  /**
   * Get system summary
   */
  getSystemSummary() {
    const signals = this.getAllSignals();
    const onlineCount = this.getOnlineSignals().length;

    return {
      systemMode: this.systemMode,
      currentStrategy: this.currentStrategy,
      totalSignals: signals.length,
      onlineSignals: onlineCount,
      offlineSignals: signals.length - onlineCount,
      signals: signals.map(s => ({
        signalId: s.signalId,
        density: s.density,
        vehicleCount: s.vehicleCount,
        status: s.status
      }))
    };
  }

  /**
   * Get historical data for a signal
   */
  getHistory(signalId, limit = 50) {
    const signalHistory = this.history.get(signalId) || [];
    return signalHistory.slice(-limit);
  }

  /**
   * Add data to history (private)
   */
  _addToHistory(signalId, data) {
    if (!this.history.has(signalId)) {
      this.history.set(signalId, []);
    }

    const signalHistory = this.history.get(signalId);
    signalHistory.push({
      timestamp: data.lastUpdate,
      vehicleCount: data.vehicleCount,
      density: data.density,
      avgSpeed: data.avgSpeed
    });

    // Keep only last N records
    if (signalHistory.length > this.historyLimit) {
      signalHistory.shift();
    }
  }

  /**
   * Clear all state (for testing)
   */
  reset() {
    this.signals.clear();
    this.history.clear();
    this.systemMode = 'AUTOMATIC';
    this.currentStrategy = 'ADAPTIVE';
  }
}

// Singleton instance
const signalStateManager = new SignalStateManager();

module.exports = signalStateManager;
