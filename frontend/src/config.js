// API Configuration
export const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';
export const SOCKET_URL = process.env.REACT_APP_SOCKET_URL || 'http://localhost:5000';

// Density levels
export const DENSITY = {
  LOW: 'LOW',
  MEDIUM: 'MEDIUM',
  HIGH: 'HIGH'
};

// Density colors for UI
export const DENSITY_COLORS = {
  LOW: '#4caf50',
  MEDIUM: '#ff9800',
  HIGH: '#f44336'
};

// System modes
export const SYSTEM_MODE = {
  AUTOMATIC: 'AUTOMATIC',
  MANUAL: 'MANUAL'
};

// Strategies
export const STRATEGY = {
  ADAPTIVE: 'ADAPTIVE',
  GREEN_WAVE: 'GREEN_WAVE'
};

// Signal states
export const SIGNAL_STATE = {
  RED: 'RED',
  YELLOW: 'YELLOW',
  GREEN: 'GREEN'
};

// Connection status
export const CONNECTION_STATUS = {
  ONLINE: 'ONLINE',
  OFFLINE: 'OFFLINE'
};
