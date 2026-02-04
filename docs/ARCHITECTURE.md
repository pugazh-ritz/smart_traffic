# System Architecture Document

## Overview

The Smart Traffic Management System is a distributed real-time system designed to optimize traffic flow using intelligent signal coordination. It consists of:

- **2 Signal Nodes** (Edge Devices) - Traffic signal controllers with vehicle detection
- **1 Admin Center** (Control System) - Centralized decision engine and monitoring dashboard

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     ADMIN CONTROL CENTER                     │
│  ┌────────────────┐              ┌──────────────────────┐  │
│  │  React         │              │  Node.js + Express   │  │
│  │  Dashboard     │◄────REST────►│  + Socket.IO Server  │  │
│  │  (Frontend)    │              │  (Backend)           │  │
│  └────────────────┘              └──────────────────────┘  │
│                                            │                 │
│                                    ┌───────┴────────┐       │
│                                    │  Decision      │       │
│                                    │  Engine        │       │
│                                    └────────────────┘       │
└─────────────────────────────────────────────────────────────┘
                           │
            ┌──────────────┴──────────────┐
            │      WebSocket (Socket.IO)   │
            │                              │
    ┌───────▼──────┐              ┌───────▼──────┐
    │  SIGNAL A    │              │  SIGNAL B    │
    │  (Laptop 1)  │              │  (Laptop 2)  │
    │              │              │              │
    │  ┌────────┐  │              │  ┌────────┐  │
    │  │ Camera │  │              │  │ Camera │  │
    │  │ Feed   │  │              │  │ Feed   │  │
    │  └────┬───┘  │              │  └────┬───┘  │
    │       │      │              │       │      │
    │  ┌────▼────┐ │              │  ┌────▼────┐ │
    │  │ Vehicle │ │              │  │ Vehicle │ │
    │  │Detection│ │              │  │Detection│ │
    │  └────┬────┘ │              │  └────┬────┘ │
    │       │      │              │       │      │
    │  ┌────▼────┐ │              │  ┌────▼────┐ │
    │  │ Signal  │ │              │  │ Signal  │ │
    │  │ Control │ │              │  │ Control │ │
    │  └────┬────┘ │              │  └────┬────┘ │
    │       │      │              │       │      │
    │  ┌────▼────┐ │              │  ┌────▼────┐ │
    │  │ Light   │ │              │  │ Light   │ │
    │  │ Display │ │              │  │ Display │ │
    │  └─────────┘ │              │  └─────────┘ │
    └──────────────┘              └──────────────┘
```

## System Components

### 1. Admin Control Center

#### Backend (Node.js + Express + Socket.IO)

**Responsibilities:**
- Receive real-time data from signal nodes
- Run decision engine to select traffic control strategy
- Send control commands to signals
- Maintain system state
- Provide REST API for dashboard
- Handle fail-safe scenarios

**Key Modules:**
- **State Manager**: Tracks live state of all signals
- **Strategy Engine**: Decides between ADAPTIVE and GREEN WAVE
- **Socket Handler**: Manages WebSocket connections
- **API Routes**: HTTP endpoints for dashboard

**Technology:**
- Node.js 18+
- Express.js (HTTP server)
- Socket.IO (WebSocket)
- MongoDB (optional, for history)

#### Frontend (React Dashboard)

**Responsibilities:**
- Display real-time signal status
- Visualize traffic density trends
- Provide manual control interface
- Show decision reasoning
- Monitor system health

**Features:**
- Signal status cards
- Live traffic charts
- Mode switching (AUTOMATIC/MANUAL)
- Manual override controls
- System statistics

**Technology:**
- React 18
- Socket.IO Client
- Recharts (data visualization)
- Axios (HTTP client)

### 2. Signal Nodes (Edge Devices)

**Responsibilities:**
- Capture and analyze video feed
- Detect and count vehicles
- Calculate traffic density
- Send metrics to admin
- Receive and execute control commands
- Display traffic light states

**Components:**
- Vehicle detection module (Python + OpenCV)
- Communication module (Socket.IO client)
- Signal control logic
- Display UI (traffic lights + timer)

**Technology:**
- Python 3.9+
- OpenCV (computer vision)
- YOLO or background subtraction
- Socket.IO client
- HTML/React for display

## Communication Protocol

### WebSocket Events

#### From Signal to Admin
```javascript
// Signal connects
{
  event: 'signal:connect',
  data: {
    signalId: 'A'
  }
}

// Signal sends update (every 1-2 seconds)
{
  event: 'signal:update',
  data: {
    signalId: 'A',
    vehicleCount: 34,
    density: 'HIGH',
    avgSpeed: 22,
    timestamp: 1700000000
  }
}
```

#### From Admin to Signals
```javascript
// Mode update (strategy change)
{
  event: 'mode:update',
  data: {
    mode: 'ADAPTIVE',
    minGreen: 30,
    maxGreen: 90,
    yellowTime: 5
  }
}

// OR

{
  event: 'mode:update',
  data: {
    mode: 'GREEN_WAVE',
    baseSignal: 'A',
    offsetSeconds: 180,
    speedBand: { min: 32, max: 48 }
  }
}

// Manual override
{
  event: 'manual:override',
  data: {
    greenTime: 60,
    redTime: 40,
    yellowTime: 5
  }
}
```

### REST API

#### GET /api/status
Returns complete system state.

#### POST /api/mode/manual
Switches system to manual mode.

#### POST /api/mode/automatic
Switches system to automatic mode.

#### POST /api/manual/override
Sends manual timing to specific signal.

## Decision Engine Logic

### Mode Selection

```
IF systemMode == MANUAL:
    → Do not auto-decide
    → Apply manual commands only

ELSE IF any signal has HIGH density:
    → Strategy = ADAPTIVE
    → Reason: Congestion detected

ELSE IF all signals have LOW density:
    → Strategy = GREEN WAVE
    → Reason: Smooth flow possible

ELSE:
    → Strategy = ADAPTIVE (default)
    → Reason: Mixed conditions
```

### Adaptive Mode

**Concept**: Each signal independently adjusts green time based on local congestion.

**Admin sends constraints:**
- `minGreen`: 30 seconds
- `maxGreen`: 90 seconds
- `yellowTime`: 5 seconds

**Signal calculates locally:**
```python
if density == 'HIGH':
    green_time = 90
elif density == 'MEDIUM':
    green_time = 60
else:
    green_time = 30
```

### Green Wave Mode

**Concept**: Synchronize signals so vehicles traveling at recommended speed hit consecutive green lights.

**Calculation:**
```javascript
distance = 2 km
avgSpeed = 40 km/h

travelTime = (distance / avgSpeed) * 3600
           = (2 / 40) * 3600
           = 180 seconds

// Signal B starts green 180s after Signal A
```

**Benefits:**
- No stopping for vehicles maintaining speed
- Reduced fuel consumption
- Lower emissions
- Smoother traffic flow

## Fail-Safe Mechanisms

### Signal Offline Detection
If signal doesn't send data for >5 seconds:
- Mark signal as OFFLINE
- Force remaining signals to ADAPTIVE mode
- Alert dashboard

### Connection Loss
If admin disconnects:
- Signals continue last received strategy
- Use safe default timings
- Attempt reconnection

### Invalid Data
- Validate all incoming data
- Reject outliers
- Use last known good value

## Data Flow

### Normal Operation (AUTOMATIC mode)

1. Signal A detects 45 vehicles → density = HIGH
2. Signal A sends update to admin
3. Admin decision engine evaluates
4. Decision: Use ADAPTIVE (due to HIGH density)
5. Admin broadcasts MODE_UPDATE to all signals
6. Signals apply adaptive logic
7. Signal A sets green = 90s (max)
8. Dashboard shows strategy change

### Manual Override

1. Admin user selects Signal B
2. Sets green = 75s, red = 35s
3. Clicks "Apply Override"
4. Frontend sends POST to backend
5. Backend validates and sends MANUAL_OVERRIDE
6. Signal B receives and applies immediately
7. Other signals continue current strategy

### Green Wave Activation

1. All signals report LOW density
2. Admin evaluates conditions
3. Decision: GREEN WAVE feasible
4. Calculate offset (180s)
5. Send MODE_UPDATE with sync parameters
6. Signal A starts green wave cycle
7. Signal B waits 180s, then starts green
8. Vehicles travel uninterrupted

## Scalability

### From 2 → N Signals

The system is designed to scale:

**Backend:**
- State manager uses Map structure (O(1) lookups)
- Decision engine works with any number of signals
- Socket handler supports multiple connections

**Frontend:**
- Signal cards render dynamically
- Charts adapt to signal count
- Grid layout auto-adjusts

**Green Wave:**
- Works in chains or networks
- Supports multiple base signals
- Calculates pairwise offsets

### Performance Considerations

- WebSocket for real-time (not polling)
- In-memory state (fast access)
- Optional MongoDB for history only
- Lightweight decision algorithm
- No ML overhead (rule-based)

## Security Considerations

### Authentication
- Signal nodes authenticate with signalId
- Dashboard requires admin credentials (optional)
- API keys for production

### Data Validation
- Validate all incoming metrics
- Sanitize user inputs
- Rate limiting on API

### Network Security
- Use WSS (WebSocket Secure) in production
- HTTPS for API
- Firewall rules for signal communication

## Deployment

### Development (Same Machine)
- Backend: localhost:5000
- Frontend: localhost:3000
- Signals: Connect to localhost

### Demo (3 Laptops, Same Network)
- Admin backend: 192.168.1.100:5000
- Admin dashboard: 192.168.1.100:3000
- Signal A: Connect to admin IP
- Signal B: Connect to admin IP

### Production (Cloud)
- Backend: Deployed on cloud server
- Frontend: CDN + static hosting
- Signals: Connect via internet (secured)

## Technology Choices

### Why Node.js for Backend?
- Excellent WebSocket support (Socket.IO)
- Event-driven (perfect for real-time)
- Fast development
- Large ecosystem

### Why React for Frontend?
- Component-based (reusable)
- Real-time updates (state management)
- Rich charting libraries
- Modern UI

### Why Python for Signals?
- Best for computer vision (OpenCV)
- Easy integration with ML models
- Simple scripting
- Hardware control libraries

### Why Socket.IO?
- Automatic reconnection
- Event-based messaging
- Fallback transports
- Room/namespace support

## Future Enhancements

### Phase 2
- Predictive traffic modeling
- Historical analytics dashboard
- Emergency vehicle priority
- Weather-based adjustments

### Phase 3
- Machine learning for pattern recognition
- Mobile app for traffic updates
- Integration with city traffic systems
- Cloud-based scalability

### Phase 4
- IoT sensor integration
- Pedestrian detection
- Multi-junction coordination
- Real-time route optimization

## Conclusion

This architecture provides:
- **Real-time responsiveness** via WebSocket
- **Intelligent decision-making** via rule engine
- **Scalability** from 2 to N signals
- **Modularity** for easy extensions
- **Realistic simulation** of smart city traffic system

The system demonstrates practical distributed computing, edge processing, and centralized coordination—core concepts in modern smart city infrastructure.
