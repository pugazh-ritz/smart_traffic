# Signal Node Setup Guide for Other Laptops

## What You Need on Each Signal Laptop

### Laptop 1 (Signal A) and Laptop 2 (Signal B)

---

## ⚠️ IMPORTANT: For Real Vehicle Detection from Video

**Use Option 2 below** - it detects vehicles from actual video feed instead of random numbers.

---

## Option 1: Simple Simulator (Random Numbers - For Testing Only)

### Installation

```bash
# Install Python Socket.IO client
pip install python-socketio
```

### Code for Signal A (`signal_a.py`)

```python
import socketio
import time
import random

# CHANGE THIS to your admin laptop's IP address
ADMIN_URL = 'http://192.168.1.100:5000'  # Get from ipconfig on admin laptop
SIGNAL_ID = 'A'

sio = socketio.Client()

@sio.on('connect')
def on_connect():
    print(f'✓ Connected to admin server')
    sio.emit('signal:connect', {'signalId': SIGNAL_ID})

@sio.on('connected')
def on_registered(data):
    print(f'✓ Registered as Signal {SIGNAL_ID}')

@sio.on('mode:update')
def on_mode_update(data):
    print(f'\n[Mode Change] {data["mode"]}')

@sio.on('manual:override')
def on_manual_override(data):
    if data['signalId'] == SIGNAL_ID:
        print(f'\n[Manual Override] → {data["state"]}')

@sio.on('strategy:change')
def on_strategy_change(data):
    print(f'\n[Strategy] {data["strategy"]} - {data["reason"]}')

def main():
    print(f'Signal {SIGNAL_ID} - Connecting to {ADMIN_URL}...')
    
    try:
        sio.connect(ADMIN_URL)
        
        while True:
            # Simulate vehicle detection
            vehicle_count = random.randint(10, 45)
            
            if vehicle_count < 15:
                density = 'LOW'
            elif vehicle_count < 30:
                density = 'MEDIUM'
            else:
                density = 'HIGH'
            
            data = {
                'signalId': SIGNAL_ID,
                'vehicleCount': vehicle_count,
                'density': density,
                'currentState': 'RED',
                'timestamp': int(time.time() * 1000)
            }
            
            sio.emit('signal:update', data)
            print(f'[{time.strftime("%H:%M:%S")}] Vehicles: {vehicle_count} | Density: {density}')
            
            time.sleep(3)
            
    except KeyboardInterrupt:
        print(f'\nSignal {SIGNAL_ID} disconnecting...')
        sio.disconnect()

if __name__ == '__main__':
    main()
```

### Code for Signal B (`signal_b.py`)

**Exactly the same code**, just change line 7:
```python
SIGNAL_ID = 'B'  # <-- Only change this
```

---

## Option 2: With Real Camera/Video Detection ✅ RECOMMENDED

This option detects **actual vehicles** from video feed or camera.

### Installation

```bash
pip install python-socketio opencv-python numpy
```

### Setup on Each Laptop

Copy `signal-node-with-camera.py` from the admin laptop to each signal laptop.

**Edit the configuration:**

**For Signal A:**
```python
ADMIN_URL = 'http://192.168.1.100:5000'  # Your admin IP
SIGNAL_ID = 'A'
VIDEO_SOURCE = 'traffic_video_a.mp4'  # Path to your video file
# VIDEO_SOURCE = 0  # Or use webcam
```

**For Signal B:**
```python
ADMIN_URL = 'http://192.168.1.100:5000'  # Your admin IP
SIGNAL_ID = 'B'
VIDEO_SOURCE = 'traffic_video_b.mp4'  # Path to your video file
# VIDEO_SOURCE = 0  # Or use webcam
```

### How to Run

1. Place your video file in the same folder as the script
2. Update the configuration (IP, SIGNAL_ID, VIDEO_SOURCE)
3. Run:
   ```bash
   python signal-node-with-camera.py
   ```

### What It Does

✅ Opens your video file or webcam
✅ Detects moving vehicles using background subtraction
✅ Counts vehicles in each frame
✅ Calculates density (LOW/MEDIUM/HIGH)
✅ Sends real counts to admin every 3 seconds
✅ Shows detection window with bounding boxes

---

## Setup Steps

### On Admin Laptop (Once)

1. Get your IP address:
   ```powershell
   ipconfig
   ```
   Example: `192.168.1.100`

2. Start backend:
   ```powershell
   cd c:\smart-traffic-admin\backend
   npm start
   ```

3. Start frontend:
   ```powershell
   cd c:\smart-traffic-admin\frontend
   npm start
   ```

### On Signal Laptop A

1. Create folder: `C:\signal-a\`

2. Create file: `signal_a.py` (copy code from above)

3. Update admin IP in the file:
   ```python
   ADMIN_URL = 'http://192.168.1.100:5000'  # Your admin IP
   ```

4. Install dependencies:
   ```bash
   pip install python-socketio
   ```

5. Run:
   ```bash
   cd C:\signal-a
   python signal_a.py
   ```

### On Signal Laptop B

Same steps, but:
- Create folder: `C:\signal-b\`
- Use `signal_b.py` with `SIGNAL_ID = 'B'`

---

## Network Configuration

### Important: All Laptops Must Be on Same WiFi

1. **Admin Laptop**: 
   - IP: `192.168.1.100` (example)
   - Runs backend on port 5000

2. **Signal Laptop A**: 
   - Connects to: `http://192.168.1.100:5000`
   - Sends: Signal A data

3. **Signal Laptop B**: 
   - Connects to: `http://192.168.1.100:5000`
   - Sends: Signal B data

### Firewall Configuration (Windows)

Allow port 5000 on admin laptop:

```powershell
# Run on Admin laptop as Administrator
New-NetFirewallRule -DisplayName "Traffic Admin Server" -Direction Inbound -LocalPort 5000 -Protocol TCP -Action Allow
```

---

## What Each Signal Sends

Every 3 seconds:

```python
{
    'signalId': 'A',           # or 'B'
    'vehicleCount': 25,        # Number of vehicles detected
    'density': 'MEDIUM',       # LOW / MEDIUM / HIGH
    'currentState': 'RED',     # RED / YELLOW / GREEN
    'timestamp': 1706659200    # Unix timestamp
}
```

---

## What Each Signal Receives

### Strategy Changes
```python
{
    'strategy': 'ADAPTIVE',
    'reason': 'HIGH density detected',
    'timings': {
        'A': {'minGreen': 30, 'maxGreen': 90}
    }
}
```

### Manual Overrides
```python
{
    'signalId': 'A',
    'state': 'GREEN'
}
```

### Mode Updates
```python
{
    'mode': 'AUTOMATIC'  # or 'MANUAL'
}
```

---

## Testing Connection

### Test 1: Ping Admin
```bash
ping 192.168.1.100
```

### Test 2: Check Port
```powershell
Test-NetConnection -ComputerName 192.168.1.100 -Port 5000
```

### Test 3: Watch Admin Terminal
On admin laptop, you should see:
```
[Socket] Signal A connected
[Socket] Signal B connected
[Signal Update] A - Vehicles: 15, Density: LOW
[Signal Update] B - Vehicles: 28, Density: MEDIUM
```

---

## Troubleshooting

### Signal Can't Connect

1. **Check admin backend is running**: Look for "HTTP Server running on port 5000"

2. **Verify IP address**: Run `ipconfig` on admin, update signal scripts

3. **Check firewall**: Disable temporarily to test

4. **Check same WiFi**: All devices must be on same network

### No Data Showing on Dashboard

1. **Verify signals connected**: Check backend terminal logs

2. **Check browser console**: Press F12, look for errors

3. **Refresh dashboard**: Hard refresh with Ctrl+F5

---

## File Structure on Signal Laptops

```
C:\signal-a\           (or signal-b)
├── signal_a.py        Main program
├── videos\            Optional test videos
│   └── traffic.mp4
└── requirements.txt   Dependencies list
```

---

## Next Steps

1. Set up Signal A laptop first
2. Test connection with admin
3. Verify data appears on dashboard
4. Set up Signal B laptop
5. Watch both signals coordinate

**You're ready to deploy! 🚦**