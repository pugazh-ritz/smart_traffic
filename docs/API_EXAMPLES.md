# Example Payloads and API Responses

## WebSocket Event Examples

### 1. Signal Connection

**From Signal to Admin:**
```json
{
  "event": "signal:connect",
  "data": {
    "signalId": "A",
    "timestamp": 1706534400000
  }
}
```

**Admin Response:**
```json
{
  "event": "connected",
  "data": {
    "signalId": "A",
    "message": "Connected to admin control center",
    "timestamp": 1706534400100
  }
}
```

### 2. Traffic Data Update

**From Signal to Admin:**
```json
{
  "event": "signal:update",
  "data": {
    "signalId": "A",
    "vehicleCount": 34,
    "density": "HIGH",
    "avgSpeed": 22,
    "timestamp": 1706534402000
  }
}
```

### 3. Mode Update (ADAPTIVE)

**From Admin to Signals:**
```json
{
  "event": "mode:update",
  "data": {
    "mode": "ADAPTIVE",
    "minGreen": 30,
    "maxGreen": 90,
    "yellowTime": 5,
    "instruction": "Calculate green time based on local density",
    "formula": "greenTime = minGreen + (density_factor * (maxGreen - minGreen))",
    "decision": {
      "reason": "HIGH density detected - optimizing for congestion",
      "timestamp": 1706534405000
    }
  }
}
```

### 4. Mode Update (GREEN WAVE)

**From Admin to Signals:**
```json
{
  "event": "mode:update",
  "data": {
    "mode": "GREEN_WAVE",
    "baseSignal": "A",
    "offsetSeconds": 180,
    "distance": 2,
    "speedBand": {
      "min": 32,
      "max": 48,
      "optimal": 40
    },
    "instruction": "Signal A starts green wave, others follow with calculated offset",
    "driverMessage": "Maintain 32-48 km/h for uninterrupted flow",
    "decision": {
      "reason": "LOW density on all signals - enabling green wave coordination",
      "timestamp": 1706534420000
    }
  }
}
```

### 5. Manual Override

**From Admin to Specific Signal:**
```json
{
  "event": "manual:override",
  "data": {
    "mode": "MANUAL",
    "greenTime": 75,
    "redTime": 35,
    "yellowTime": 5,
    "timestamp": 1706534450000
  }
}
```

### 6. System State Broadcast

**From Admin to Dashboard:**
```json
{
  "event": "state:update",
  "data": {
    "systemMode": "AUTOMATIC",
    "currentStrategy": "ADAPTIVE",
    "totalSignals": 2,
    "onlineSignals": 2,
    "offlineSignals": 0,
    "signals": [
      {
        "signalId": "A",
        "density": "HIGH",
        "vehicleCount": 47,
        "status": "ONLINE"
      },
      {
        "signalId": "B",
        "density": "MEDIUM",
        "vehicleCount": 28,
        "status": "ONLINE"
      }
    ],
    "decision": {
      "currentStrategy": "ADAPTIVE",
      "reason": "HIGH density detected - optimizing for congestion",
      "timestamp": 1706534460000,
      "confidence": "high",
      "nextReview": "Continuous (updates every 2 seconds)"
    },
    "timestamp": 1706534460500
  }
}
```

---

## REST API Examples

### GET /api/status

**Response:**
```json
{
  "success": true,
  "data": {
    "systemMode": "AUTOMATIC",
    "currentStrategy": "ADAPTIVE",
    "totalSignals": 2,
    "onlineSignals": 2,
    "offlineSignals": 0,
    "signals": [
      {
        "signalId": "A",
        "density": "HIGH",
        "vehicleCount": 47,
        "status": "ONLINE"
      },
      {
        "signalId": "B",
        "density": "MEDIUM",
        "vehicleCount": 28,
        "status": "ONLINE"
      }
    ],
    "decision": {
      "currentStrategy": "ADAPTIVE",
      "reason": "HIGH density detected - optimizing for congestion",
      "timestamp": 1706534460000,
      "confidence": "high",
      "nextReview": "Continuous (updates every 2 seconds)"
    },
    "statistics": {
      "totalDecisions": 45,
      "adaptiveCount": 32,
      "greenWaveCount": 13,
      "adaptivePercentage": "71.1",
      "greenWavePercentage": "28.9"
    },
    "timestamp": 1706534470000
  }
}
```

### GET /api/signals

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "signalId": "A",
      "vehicleCount": 47,
      "density": "HIGH",
      "avgSpeed": 22,
      "lastUpdate": 1706534470000,
      "status": "ONLINE"
    },
    {
      "signalId": "B",
      "vehicleCount": 28,
      "density": "MEDIUM",
      "avgSpeed": 35,
      "lastUpdate": 1706534469500,
      "status": "ONLINE"
    }
  ]
}
```

### GET /api/signals/A

**Response:**
```json
{
  "success": true,
  "data": {
    "signalId": "A",
    "vehicleCount": 47,
    "density": "HIGH",
    "avgSpeed": 22,
    "lastUpdate": 1706534470000,
    "status": "ONLINE"
  }
}
```

### GET /api/signals/A/history?limit=5

**Response:**
```json
{
  "success": true,
  "data": {
    "signalId": "A",
    "history": [
      {
        "timestamp": 1706534460000,
        "vehicleCount": 45,
        "density": "HIGH",
        "avgSpeed": 20
      },
      {
        "timestamp": 1706534462000,
        "vehicleCount": 46,
        "density": "HIGH",
        "avgSpeed": 21
      },
      {
        "timestamp": 1706534464000,
        "vehicleCount": 48,
        "density": "HIGH",
        "avgSpeed": 22
      },
      {
        "timestamp": 1706534466000,
        "vehicleCount": 47,
        "density": "HIGH",
        "avgSpeed": 23
      },
      {
        "timestamp": 1706534468000,
        "vehicleCount": 47,
        "density": "HIGH",
        "avgSpeed": 22
      }
    ]
  }
}
```

### POST /api/mode/manual

**Request:**
```json
(No body required)
```

**Response:**
```json
{
  "success": true,
  "message": "System switched to MANUAL mode",
  "mode": "MANUAL"
}
```

### POST /api/mode/automatic

**Response:**
```json
{
  "success": true,
  "message": "System switched to AUTOMATIC mode",
  "mode": "AUTOMATIC"
}
```

### POST /api/manual/override

**Request:**
```json
{
  "signalId": "A",
  "greenTime": 75,
  "redTime": 35,
  "yellowTime": 5
}
```

**Response:**
```json
{
  "success": true,
  "message": "Manual override sent to signal A",
  "config": {
    "mode": "MANUAL",
    "greenTime": 75,
    "redTime": 35,
    "yellowTime": 5
  }
}
```

**Error Response (signal not connected):**
```json
{
  "success": false,
  "error": "Signal A not connected"
}
```

**Error Response (invalid timing):**
```json
{
  "success": false,
  "error": "greenTime must be between 10 and 120 seconds"
}
```

### POST /api/strategy/force

**Request:**
```json
{
  "strategy": "GREEN_WAVE"
}
```

**Response:**
```json
{
  "success": true,
  "message": "Strategy forced to GREEN_WAVE",
  "strategy": "GREEN_WAVE"
}
```

### GET /api/decision/explanation

**Response:**
```json
{
  "success": true,
  "data": {
    "explanation": {
      "currentStrategy": "ADAPTIVE",
      "reason": "HIGH density detected - optimizing for congestion",
      "timestamp": 1706534500000,
      "confidence": "high",
      "nextReview": "Continuous (updates every 2 seconds)"
    },
    "greenWaveFeasibility": {
      "feasible": false,
      "reason": "Not all signals have LOW density"
    }
  }
}
```

### GET /api/config/green-wave?baseSignal=A&speed=40

**Response:**
```json
{
  "success": true,
  "data": {
    "mode": "GREEN_WAVE",
    "baseSignal": "A",
    "offsetSeconds": 180,
    "distance": 2,
    "speedBand": {
      "min": 32,
      "max": 48,
      "optimal": 40
    },
    "instruction": "Signal A starts green wave, others follow with calculated offset",
    "driverMessage": "Maintain 32-48 km/h for uninterrupted flow"
  }
}
```

### GET /api/config/adaptive

**Response:**
```json
{
  "success": true,
  "data": {
    "mode": "ADAPTIVE",
    "minGreen": 30,
    "maxGreen": 90,
    "yellowTime": 5,
    "instruction": "Calculate green time based on local density",
    "formula": "greenTime = minGreen + (density_factor * (maxGreen - minGreen))"
  }
}
```

### GET /api/statistics

**Response:**
```json
{
  "success": true,
  "data": {
    "decisions": {
      "totalDecisions": 120,
      "adaptiveCount": 85,
      "greenWaveCount": 35,
      "adaptivePercentage": "70.8",
      "greenWavePercentage": "29.2"
    },
    "system": {
      "systemMode": "AUTOMATIC",
      "currentStrategy": "ADAPTIVE",
      "totalSignals": 2,
      "onlineSignals": 2,
      "offlineSignals": 0,
      "signals": [
        {
          "signalId": "A",
          "density": "HIGH",
          "vehicleCount": 47,
          "status": "ONLINE"
        },
        {
          "signalId": "B",
          "density": "MEDIUM",
          "vehicleCount": 28,
          "status": "ONLINE"
        }
      ]
    }
  }
}
```

---

## Error Responses

### 404 - Signal Not Found

```json
{
  "success": false,
  "error": "Signal C not found"
}
```

### 400 - Bad Request

```json
{
  "success": false,
  "error": "signalId, greenTime, and redTime are required"
}
```

### 500 - Internal Server Error

```json
{
  "success": false,
  "error": "Internal server error",
  "message": "Detailed error message"
}
```

---

## Testing with curl

### Get system status
```bash
curl http://localhost:5000/api/status
```

### Switch to manual mode
```bash
curl -X POST http://localhost:5000/api/mode/manual
```

### Send manual override
```bash
curl -X POST http://localhost:5000/api/manual/override \
  -H "Content-Type: application/json" \
  -d '{
    "signalId": "A",
    "greenTime": 75,
    "redTime": 35
  }'
```

### Force strategy
```bash
curl -X POST http://localhost:5000/api/strategy/force \
  -H "Content-Type: application/json" \
  -d '{"strategy": "GREEN_WAVE"}'
```
