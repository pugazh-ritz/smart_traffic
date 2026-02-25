/**
 * Signal B Simulator - Junction B
 * Simulates a traffic signal node sending real-time data to admin server
 */

const io = require('socket.io-client');

// Configuration
const ADMIN_URL = 'http://localhost:5000';
const SIGNAL_ID = 'B';
const UPDATE_INTERVAL = 3000; // Send update every 3 seconds

// Signal state
let currentState = 'GREEN';
let vehicleCount = 0;
let density = 'LOW';
let greenWaveTimer = null;

// Density thresholds
const DENSITY_THRESHOLDS = {
  LOW_TO_MEDIUM: 15,
  MEDIUM_TO_HIGH: 30
};

console.log('╔════════════════════════════════════════════════════╗');
console.log('║         Traffic Signal B - Node Simulator         ║');
console.log('╚════════════════════════════════════════════════════╝\n');

// Connect to admin server
const socket = io(ADMIN_URL, {
  transports: ['websocket', 'polling']
});

socket.on('connect', () => {
  console.log(`✓ Connected to admin server: ${ADMIN_URL}`);
  console.log(`  Socket ID: ${socket.id}\n`);

  // Register as Signal B
  socket.emit('signal:connect', {
    signalId: SIGNAL_ID,
    timestamp: Date.now()
  });
});

socket.on('connected', (data) => {
  console.log(`✓ Registered as Signal ${SIGNAL_ID}`);
  console.log(`  Message: ${data.message}\n`);
  console.log('Starting traffic simulation...\n');

  // Start sending updates
  startSimulation();
});

socket.on('strategy:change', (data) => {
  console.log(`\n[Strategy Change] ${data.strategy}`);
  console.log(`  Reason: ${data.reason || 'N/A'}`);
  
  if (data.timings) {
    console.log(`  New timings for ${SIGNAL_ID}:`, data.timings[SIGNAL_ID]);
  }
});

socket.on('manual:override', (data) => {
  console.log(`\n[Manual Override] Signal ${data.signalId} → ${data.state}`);
  if (data.signalId === SIGNAL_ID) {
    currentState = data.state;
    console.log(`  Local state updated to ${currentState}`);
  }
});

socket.on('mode:update', (data) => {
  console.log(`\n[Mode Change] System mode: ${data.mode}`);

  if (data.mode !== 'GREEN_WAVE') {
    if (greenWaveTimer) {
      clearTimeout(greenWaveTimer);
      greenWaveTimer = null;
    }
    return;
  }

  const etaSeconds = data?.coordination?.etaToJunctionBSeconds ?? data.offsetSeconds;
  if (!etaSeconds || etaSeconds <= 0) {
    return;
  }

  currentState = 'RED';
  console.log(`  Green wave sync: waiting ${etaSeconds}s for flow from Signal A`);

  if (greenWaveTimer) {
    clearTimeout(greenWaveTimer);
  }

  greenWaveTimer = setTimeout(() => {
    currentState = 'GREEN';
    console.log(`  Green wave sync: turning GREEN for incoming platoon from Signal A`);
  }, etaSeconds * 1000);
});

socket.on('disconnect', () => {
  console.log('\n✗ Disconnected from admin server');
});

socket.on('error', (error) => {
  console.error('\n✗ Error:', error);
});

/**
 * Simulate traffic and send updates to admin
 */
function startSimulation() {
  setInterval(() => {
    // Simulate realistic traffic patterns (different pattern than Signal A)
    simulateTraffic();

    // Calculate density based on vehicle count
    density = calculateDensity(vehicleCount);

    // Send update to admin
    const update = {
      signalId: SIGNAL_ID,
      vehicleCount: vehicleCount,
      density: density,
      currentState: currentState,
      timestamp: Date.now()
    };

    socket.emit('signal:update', update);

    // Console output
    console.log(`[${new Date().toLocaleTimeString()}] Signal ${SIGNAL_ID} Update:`);
    console.log(`  Vehicles: ${vehicleCount} | Density: ${density} | State: ${currentState}`);

  }, UPDATE_INTERVAL);
}

/**
 * Simulate realistic traffic patterns (offset from Signal A)
 */
function simulateTraffic() {
  const hour = new Date().getHours();
  
  // Peak hours: 7-9 AM and 5-7 PM (slightly different pattern than A)
  let baseTraffic = 8;
  
  if ((hour >= 7 && hour <= 9) || (hour >= 17 && hour <= 19)) {
    baseTraffic = 25; // High traffic during peak hours
  } else if (hour >= 22 || hour <= 5) {
    baseTraffic = 3; // Low traffic at night
  }

  // Add random variation (-5 to +10 vehicles)
  const variation = Math.floor(Math.random() * 15) - 5;
  vehicleCount = Math.max(0, baseTraffic + variation);
}

/**
 * Calculate traffic density
 */
function calculateDensity(count) {
  if (count < DENSITY_THRESHOLDS.LOW_TO_MEDIUM) {
    return 'LOW';
  } else if (count < DENSITY_THRESHOLDS.MEDIUM_TO_HIGH) {
    return 'MEDIUM';
  } else {
    return 'HIGH';
  }
}

// Handle graceful shutdown
process.on('SIGINT', () => {
  console.log('\n\nShutting down Signal B simulator...');
  socket.disconnect();
  process.exit(0);
});
