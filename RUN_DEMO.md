# 🚀 Running the Complete Demo on Single Laptop

This guide shows you how to run the entire Smart Traffic Management System on one laptop for testing and demonstration.

## Prerequisites

✅ Dependencies installed (if not, run `npm install` in both `backend` and `frontend` folders)

---

## Quick Start - 4 Simple Steps

### 1️⃣ Start Backend Server

Open **Terminal 1** (PowerShell):
```powershell
cd c:\smart-traffic-admin\backend
npm start
```

**Wait for:** `HTTP Server running on port 5000`

---

### 2️⃣ Start Frontend Dashboard

Open **Terminal 2** (PowerShell):
```powershell
cd c:\smart-traffic-admin\frontend
npm start
```

**Wait for:** Browser opens at `http://localhost:3000`

---

### 3️⃣ Start Signal Simulators

Open **Terminal 3** (PowerShell):
```powershell
cd c:\smart-traffic-admin
.\start-signals.ps1
```

This will open **two new windows** running Signal A and Signal B simulators.

**Alternative - Manual Start:**

If you prefer to start them manually:

**Terminal 3:**
```powershell
cd c:\smart-traffic-admin
node signal-simulator-A.js
```

**Terminal 4:**
```powershell
cd c:\smart-traffic-admin
node signal-simulator-B.js
```

---

## ✅ Verify Everything is Running

You should see:

### Backend Terminal:
```
╔════════════════════════════════════════════════════╗
║  Smart Traffic Management System - Admin Server   ║
╚════════════════════════════════════════════════════╝

[Server] HTTP Server running on port 5000
[Socket] Signal A connected
[Socket] Signal B connected
```

### Dashboard (Browser):
- **System Status:** Online
- **Signal A:** Green indicator, showing vehicle count
- **Signal B:** Green indicator, showing vehicle count
- **Traffic Charts:** Real-time data flowing

### Signal A Window:
```
╔════════════════════════════════════════════════════╗
║         Traffic Signal A - Node Simulator         ║
╚════════════════════════════════════════════════════╝

✓ Connected to admin server
✓ Registered as Signal A
[12:34:56] Signal A Update:
  Vehicles: 15 | Density: LOW | State: RED
```

### Signal B Window:
```
╔════════════════════════════════════════════════════╗
║         Traffic Signal B - Node Simulator         ║
╚════════════════════════════════════════════════════╝

✓ Connected to admin server
✓ Registered as Signal B
[12:34:56] Signal B Update:
  Vehicles: 12 | Density: LOW | State: GREEN
```

---

## 🎮 Testing the System

### Test 1: Automatic Mode (Default)
1. Watch the dashboard - signals update every 3 seconds
2. The system automatically adjusts based on traffic density
3. Check backend terminal for strategy changes

### Test 2: Manual Control
1. In dashboard, click **"Switch to Manual"**
2. Use the override buttons to control signals
3. Set Signal A to GREEN, Signal B to RED
4. Watch signal simulator windows update their states

### Test 3: Strategy Changes
1. Switch back to **"Automatic"** mode
2. Backend will evaluate conditions every update
3. Watch for strategy changes in backend terminal:
   - `ADAPTIVE` - adjusts based on individual signal density
   - `GREEN_WAVE` - coordinates signals for smooth flow

---

## 📊 What You're Seeing

### Simulated Traffic Patterns
- **Peak hours (7-9 AM, 5-7 PM):** Higher vehicle counts
- **Night time (10 PM - 5 AM):** Lower vehicle counts
- **Random variations:** Realistic traffic fluctuations

### Density Levels
- **LOW:** < 15 vehicles
- **MEDIUM:** 15-29 vehicles
- **HIGH:** ≥ 30 vehicles

### Real-Time Features
- ✅ Live vehicle count updates
- ✅ Traffic density visualization
- ✅ Strategy decisions logged
- ✅ Signal state synchronization
- ✅ Connection status monitoring

---

## 🛑 Stopping the System

1. **Stop Signal Simulators:** Close their PowerShell windows or press `Ctrl+C`
2. **Stop Frontend:** Press `Ctrl+C` in frontend terminal
3. **Stop Backend:** Press `Ctrl+C` in backend terminal

---

## 🐛 Troubleshooting

### Signals not connecting?
- Ensure backend is running BEFORE starting signal simulators
- Check backend terminal for connection logs

### Dashboard shows "Offline"?
- Verify backend is running on port 5000
- Check browser console (F12) for errors

### Port already in use?
```powershell
# Check what's using port 5000
netstat -ano | findstr :5000

# Kill the process (replace PID with actual number)
taskkill /PID <PID> /F
```

---

## 🎯 Next Steps

- Check [DEMO_VISUALIZATION.md](DEMO_VISUALIZATION.md) for dashboard features
- Review [ARCHITECTURE.md](docs/ARCHITECTURE.md) for system design
- See [API_EXAMPLES.md](docs/API_EXAMPLES.md) for API usage
- Read [SIGNAL_NODE_GUIDE.md](docs/SIGNAL_NODE_GUIDE.md) for real hardware integration

---

**Enjoy your Smart Traffic Management System demo! 🚦**
