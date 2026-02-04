# Signal Node Implementation Guide

## Overview

This guide helps you implement the **signal node** (traffic signal edge device) that connects to the admin system.

The signal node runs on **Signal Laptop A** and **Signal Laptop B**.

## What Signal Node Does

1. **Vehicle Detection**: Analyzes video feed to count vehicles
2. **Data Transmission**: Sends traffic metrics to admin server
3. **Command Execution**: Receives and applies traffic control strategies
4. **Signal Display**: Shows traffic light states with countdown timer

## Technology Stack

### Backend (Python)
- OpenCV for video processing
- YOLO or simpler detection method
- Python Socket.IO client
- Flask (optional, for local API)

### Frontend (Display)
- HTML + JavaScript (simple)
- OR React (consistent with admin)
- OR Python GUI (Tkinter/PyQt)

## Architecture

```
signal-node/
├── detection/
│   ├── detector.py          # Vehicle detection
│   ├── tracker.py           # Object tracking
│   └── density.py           # Density calculation
├── communication/
│   └── admin_client.py      # Socket.IO connection
├── signal_control/
│   ├── adaptive.py          # Adaptive logic
│   ├── green_wave.py        # Green wave logic
│   └── manual.py            # Manual mode
├── ui/
│   └── signal_display.html  # Traffic light UI
├── videos/
│   ├── low_traffic.mp4
│   ├── medium_traffic.mp4
│   └── high_traffic.mp4
└── main.py                  # Entry point
```

## Step-by-Step Implementation

### Step 1: Install Dependencies

```bash
pip install opencv-python numpy python-socketio flask-socketio ultralytics
```

### Step 2: Socket.IO Connection

```python
# communication/admin_client.py
import socketio

sio = socketio.Client()
ADMIN_URL = 'http://192.168.1.100:5000'  # Admin server IP

def connect_to_admin(signal_id):
    sio.connect(ADMIN_URL)
    sio.emit('signal:connect', {'signalId': signal_id})
    print(f'Signal {signal_id} connected to admin')

def send_update(signal_id, vehicle_count, density, avg_speed):
    data = {
        'signalId': signal_id,
        'vehicleCount': vehicle_count,
        'density': density,
        'avgSpeed': avg_speed,
        'timestamp': int(time.time() * 1000)
    }
    sio.emit('signal:update', data)

# Listen for mode updates
@sio.on('mode:update')
def on_mode_update(data):
    print('Mode update received:', data)
    apply_strategy(data)

# Listen for manual overrides
@sio.on('manual:override')
def on_manual_override(data):
    print('Manual override:', data)
    apply_manual_timing(data)
```

### Step 3: Vehicle Detection

```python
# detection/detector.py
import cv2
import numpy as np

class VehicleDetector:
    def __init__(self, video_source):
        self.cap = cv2.VideoCapture(video_source)
        self.bg_subtractor = cv2.createBackgroundSubtractorMOG2()
    
    def detect_vehicles(self):
        ret, frame = self.cap.read()
        if not ret:
            return 0
        
        # Background subtraction
        fg_mask = self.bg_subtractor.apply(frame)
        
        # Count contours
        contours, _ = cv2.findContours(
            fg_mask, 
            cv2.RETR_EXTERNAL, 
            cv2.CHAIN_APPROX_SIMPLE
        )
        
        # Filter by size
        vehicle_count = 0
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:  # Minimum vehicle size
                vehicle_count += 1
        
        return vehicle_count
    
    def calculate_density(self, vehicle_count):
        if vehicle_count < 20:
            return 'LOW'
        elif vehicle_count < 40:
            return 'MEDIUM'
        else:
            return 'HIGH'
```

### Step 4: Signal Control Logic

```python
# signal_control/adaptive.py
class AdaptiveController:
    def __init__(self, min_green=30, max_green=90):
        self.min_green = min_green
        self.max_green = max_green
    
    def calculate_green_time(self, density):
        if density == 'HIGH':
            return self.max_green
        elif density == 'MEDIUM':
            return (self.min_green + self.max_green) // 2
        else:
            return self.min_green
```

```python
# signal_control/green_wave.py
class GreenWaveController:
    def __init__(self, signal_id, base_signal='A', offset=0):
        self.signal_id = signal_id
        self.base_signal = base_signal
        self.offset = offset
    
    def should_start_green(self, base_start_time):
        if self.signal_id == self.base_signal:
            return True
        
        current_time = time.time()
        expected_start = base_start_time + self.offset
        
        return current_time >= expected_start
```

### Step 5: Main Loop

```python
# main.py
import time
from detection.detector import VehicleDetector
from communication.admin_client import connect_to_admin, send_update

SIGNAL_ID = 'A'  # Change to 'B' for second laptop
VIDEO_SOURCE = 'videos/medium_traffic.mp4'

def main():
    # Connect to admin
    connect_to_admin(SIGNAL_ID)
    
    # Initialize detector
    detector = VehicleDetector(VIDEO_SOURCE)
    
    # Main loop
    while True:
        # Detect vehicles
        vehicle_count = detector.detect_vehicles()
        density = detector.calculate_density(vehicle_count)
        
        # Send to admin
        send_update(SIGNAL_ID, vehicle_count, density, avg_speed=35)
        
        # Wait 2 seconds
        time.sleep(2)

if __name__ == '__main__':
    main()
```

### Step 6: Signal Display UI

```html
<!-- ui/signal_display.html -->
<!DOCTYPE html>
<html>
<head>
    <title>Signal A Display</title>
    <style>
        body {
            background: #222;
            color: white;
            font-family: Arial;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            height: 100vh;
            margin: 0;
        }
        .signal-id {
            font-size: 3rem;
            margin-bottom: 30px;
        }
        .traffic-light {
            width: 150px;
            height: 400px;
            background: #333;
            border-radius: 20px;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: space-around;
            padding: 20px;
        }
        .light {
            width: 100px;
            height: 100px;
            border-radius: 50%;
            opacity: 0.3;
        }
        .light.active {
            opacity: 1;
            box-shadow: 0 0 30px;
        }
        .red { background: #f44336; }
        .yellow { background: #ffeb3b; }
        .green { background: #4caf50; }
        .timer {
            font-size: 4rem;
            margin: 30px;
        }
        .mode {
            font-size: 1.5rem;
            margin-top: 20px;
        }
    </style>
</head>
<body>
    <div class="signal-id">SIGNAL A</div>
    <div class="traffic-light">
        <div class="light red" id="red"></div>
        <div class="light yellow" id="yellow"></div>
        <div class="light green" id="green"></div>
    </div>
    <div class="timer" id="timer">--</div>
    <div class="mode" id="mode">MODE: WAITING</div>
    
    <script src="https://cdn.socket.io/4.6.0/socket.io.min.js"></script>
    <script>
        const socket = io('http://192.168.1.100:5000');
        
        // Update display based on mode
        socket.on('mode:update', (data) => {
            document.getElementById('mode').innerText = `MODE: ${data.mode}`;
            // Apply timing logic here
        });
    </script>
</body>
</html>
```

## Configuration

### For Signal A
```python
SIGNAL_ID = 'A'
VIDEO_SOURCE = 'videos/medium_traffic.mp4'
```

### For Signal B
```python
SIGNAL_ID = 'B'
VIDEO_SOURCE = 'videos/low_traffic.mp4'
```

## Testing

1. **Test Detection Locally**:
   ```bash
   python detection/detector.py
   ```

2. **Test Connection**:
   ```bash
   python communication/admin_client.py
   ```

3. **Run Full System**:
   ```bash
   python main.py
   ```

## Integration with Admin

Signal nodes communicate via these events:

**Send to admin:**
- `signal:connect` - On startup
- `signal:update` - Every 2 seconds

**Receive from admin:**
- `mode:update` - Strategy change
- `manual:override` - Manual timing

## Troubleshooting

**No video feed:**
- Check video file path
- Try different video codec

**Connection refused:**
- Verify admin server IP
- Check firewall settings
- Ensure same network

**Detection not working:**
- Lower contour area threshold
- Try different background subtractor
- Use YOLO for better accuracy

## Recommended Video Feeds

Record or download:
- **Low traffic**: 5-10 vehicles
- **Medium traffic**: 20-30 vehicles
- **High traffic**: 40+ vehicles

Videos should be:
- 30-60 seconds long
- Loop continuously
- Similar road angle

## Next Steps

1. Implement basic detection
2. Connect to admin server
3. Test mode switching
4. Add signal display UI
5. Test green wave synchronization
