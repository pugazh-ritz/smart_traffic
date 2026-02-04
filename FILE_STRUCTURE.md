# Project File Structure

```
smart-traffic-admin/
│
├── README.md                      # Project overview and features
├── PROJECT_SUMMARY.md             # Comprehensive project documentation
├── QUICK_START.md                 # Quick setup guide for 3-laptop demo
├── setup.ps1                      # Automated installation script
├── start-backend.ps1              # Backend startup script
├── start-frontend.ps1             # Frontend startup script
│
├── backend/                       # Node.js + Express + Socket.IO Server
│   ├── package.json               # Backend dependencies
│   ├── .env.example               # Environment configuration template
│   ├── README.md                  # Backend setup guide
│   │
│   └── src/
│       ├── index.js               # Server entry point
│       │
│       ├── config/
│       │   └── constants.js       # System constants and configuration
│       │
│       ├── state/
│       │   └── signalState.js     # Live signal state management
│       │
│       ├── decision/
│       │   └── strategyEngine.js  # Traffic control decision logic
│       │
│       ├── sockets/
│       │   └── signalHandler.js   # WebSocket event handlers
│       │
│       └── routes/
│           └── api.js             # REST API endpoints
│
├── frontend/                      # React Dashboard Application
│   ├── package.json               # Frontend dependencies
│   ├── README.md                  # Frontend setup guide
│   │
│   ├── public/
│   │   └── index.html             # HTML template
│   │
│   └── src/
│       ├── index.jsx              # React entry point
│       ├── index.css              # Global styles
│       ├── App.jsx                # Main application component
│       ├── App.css                # App styles
│       ├── config.js              # Frontend configuration
│       │
│       ├── components/
│       │   ├── SignalCard.jsx     # Signal status display component
│       │   ├── SignalCard.css
│       │   ├── ControlPanel.jsx   # Mode and manual controls
│       │   ├── ControlPanel.css
│       │   ├── SystemStatus.jsx   # System overview component
│       │   ├── SystemStatus.css
│       │   ├── TrafficChart.jsx   # Historical data charts
│       │   └── TrafficChart.css
│       │
│       └── services/
│           ├── apiService.js      # HTTP API client
│           └── socketService.js   # WebSocket client
│
└── docs/                          # Documentation
    ├── ARCHITECTURE.md            # System architecture and design
    ├── SIGNAL_NODE_GUIDE.md       # Implementation guide for signal nodes
    └── API_EXAMPLES.md            # API reference with examples
```

## File Descriptions

### Root Level

| File | Purpose |
|------|---------|
| `README.md` | Project overview, features, and introduction |
| `PROJECT_SUMMARY.md` | Complete project documentation and talking points |
| `QUICK_START.md` | Step-by-step setup guide for demo |
| `setup.ps1` | Automated installation of all dependencies |
| `start-backend.ps1` | Quick backend startup script |
| `start-frontend.ps1` | Quick frontend startup script |

### Backend (`backend/`)

#### Core Files
| File | Lines | Purpose |
|------|-------|---------|
| `src/index.js` | 80 | Main server, Express + Socket.IO setup |
| `src/config/constants.js` | 60 | System constants, modes, events |
| `src/state/signalState.js` | 180 | Signal state management and history |
| `src/decision/strategyEngine.js` | 250 | Decision engine (ADAPTIVE vs GREEN_WAVE) |
| `src/sockets/signalHandler.js` | 200 | WebSocket connection and event handling |
| `src/routes/api.js` | 230 | REST API endpoints (15+ routes) |

**Total Backend Code:** ~1,000 lines

#### Dependencies
```json
{
  "express": "^4.18.2",
  "socket.io": "^4.6.1",
  "cors": "^2.8.5",
  "mongoose": "^8.0.0",
  "dotenv": "^16.3.1"
}
```

### Frontend (`frontend/`)

#### Core Files
| File | Lines | Purpose |
|------|-------|---------|
| `src/App.jsx` | 150 | Main application logic and layout |
| `src/components/SignalCard.jsx` | 80 | Individual signal status display |
| `src/components/ControlPanel.jsx` | 180 | Mode controls and manual override |
| `src/components/SystemStatus.jsx` | 90 | System overview and decision display |
| `src/components/TrafficChart.jsx` | 100 | Historical traffic visualization |
| `src/services/apiService.js` | 100 | HTTP API client methods |
| `src/services/socketService.js` | 80 | WebSocket connection management |

**Total Frontend Code:** ~1,200 lines (including CSS)

#### Dependencies
```json
{
  "react": "^18.2.0",
  "react-dom": "^18.2.0",
  "socket.io-client": "^4.6.1",
  "recharts": "^2.10.0",
  "axios": "^1.6.0"
}
```

### Documentation (`docs/`)

| File | Pages | Content |
|------|-------|---------|
| `ARCHITECTURE.md` | 10 | System design, data flow, scalability |
| `SIGNAL_NODE_GUIDE.md` | 8 | Implementation guide with code examples |
| `API_EXAMPLES.md` | 6 | Complete API reference and payloads |

**Total Documentation:** ~2,000 lines

## Technology Stack Summary

### Backend
- **Runtime:** Node.js 18+
- **Framework:** Express.js
- **Real-time:** Socket.IO
- **Database:** MongoDB (optional)
- **Language:** JavaScript (ES6+)

### Frontend
- **Library:** React 18
- **Charts:** Recharts
- **HTTP Client:** Axios
- **WebSocket:** Socket.IO Client
- **Language:** JavaScript (JSX)

### Signal Nodes (not included in this repo)
- **Language:** Python 3.9+
- **Computer Vision:** OpenCV
- **Detection:** YOLO / Background Subtraction
- **Communication:** Python Socket.IO Client

## Key Metrics

| Metric | Value |
|--------|-------|
| Total Files | 30+ |
| Total Lines of Code | ~2,500 |
| Backend Modules | 6 |
| Frontend Components | 5 |
| API Endpoints | 15+ |
| Socket Events | 8 |
| Documentation Pages | 24 |
| Setup Scripts | 3 |

## Installation Size

| Component | Size |
|-----------|------|
| Backend `node_modules` | ~50 MB |
| Frontend `node_modules` | ~200 MB |
| Source Code | ~500 KB |
| Documentation | ~100 KB |
| **Total** | **~250 MB** |

## Development vs Production

### Development Files (included)
- Source code with comments
- `.env.example` files
- Development dependencies
- Documentation markdown files
- Setup scripts

### Production Files (to be generated)
- Minified frontend build (`npm run build`)
- Environment-specific configs
- PM2 process files
- Docker configurations (optional)
- SSL certificates (for WSS)

## Excluded Files (not in repo)

These should be created locally or are auto-generated:

```
.env                  # Environment variables (created from .env.example)
node_modules/         # Dependencies (installed via npm install)
build/                # Production build (generated by npm run build)
dist/                 # Distribution files
.vscode/              # VS Code settings (user-specific)
*.log                 # Log files
.DS_Store             # MacOS files
```

## File Naming Conventions

- **Components:** PascalCase (e.g., `SignalCard.jsx`)
- **Services:** camelCase (e.g., `apiService.js`)
- **Config:** lowercase (e.g., `constants.js`)
- **Documentation:** UPPERCASE (e.g., `README.md`)
- **Scripts:** kebab-case (e.g., `start-backend.ps1`)

## Code Organization Principles

1. **Separation of Concerns**
   - Backend logic separate from frontend
   - State management separate from UI
   - API routes separate from socket handlers

2. **Modularity**
   - Each module has single responsibility
   - Easy to test independently
   - Can be replaced without breaking others

3. **Scalability**
   - State manager uses Map (O(1) operations)
   - Event-driven architecture
   - Supports N signals, not just 2

4. **Maintainability**
   - Clear file structure
   - Consistent naming
   - Comprehensive comments
   - Documentation alongside code

## Getting Started

### Quick Install
```powershell
# Run installation script
.\setup.ps1
```

### Manual Install
```powershell
# Backend
cd backend
npm install

# Frontend (new terminal)
cd frontend
npm install
```

### Running the System
```powershell
# Terminal 1: Backend
.\start-backend.ps1

# Terminal 2: Frontend
.\start-frontend.ps1
```

## Next Steps

1. **For Development:**
   - Modify `backend/src/decision/strategyEngine.js` for algorithm changes
   - Customize `frontend/src/components/` for UI changes
   - Update `backend/src/config/constants.js` for configuration

2. **For Deployment:**
   - Build frontend: `cd frontend && npm run build`
   - Set environment variables in production
   - Use process manager (PM2) for backend
   - Configure reverse proxy (Nginx)

3. **For Extension:**
   - Implement signal node (see `docs/SIGNAL_NODE_GUIDE.md`)
   - Add MongoDB models in `backend/src/models/`
   - Create additional dashboard views
   - Integrate real camera feeds

## Support

Refer to individual README files in each directory for component-specific details.
