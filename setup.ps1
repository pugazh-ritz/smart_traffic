# Smart Traffic Admin System - Setup Script
# Run this script to install all dependencies

Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Smart Traffic Management System" -ForegroundColor Cyan
Write-Host "Installation Script" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Check Node.js
Write-Host "Checking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "✓ Node.js installed: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js not found!" -ForegroundColor Red
    Write-Host "  Please install Node.js 18+ from https://nodejs.org" -ForegroundColor Red
    exit 1
}

# Check npm
Write-Host "Checking npm..." -ForegroundColor Yellow
try {
    $npmVersion = npm --version
    Write-Host "✓ npm installed: $npmVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ npm not found!" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Installing Backend Dependencies" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Navigate to backend
Set-Location backend

# Install backend dependencies
Write-Host "Running npm install in backend..." -ForegroundColor Yellow
npm install

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Backend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✗ Backend installation failed" -ForegroundColor Red
    exit 1
}

# Create .env file if not exists
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
    Write-Host "✓ .env file created" -ForegroundColor Green
} else {
    Write-Host "✓ .env file already exists" -ForegroundColor Green
}

# Go back to root
Set-Location ..

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Installing Frontend Dependencies" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

# Navigate to frontend
Set-Location frontend

# Install frontend dependencies
Write-Host "Running npm install in frontend..." -ForegroundColor Yellow
npm install

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Frontend dependencies installed" -ForegroundColor Green
} else {
    Write-Host "✗ Frontend installation failed" -ForegroundColor Red
    Set-Location ..
    exit 1
}

# Create .env file for frontend
if (-not (Test-Path ".env")) {
    Write-Host "Creating .env file for frontend..." -ForegroundColor Yellow
    @"
REACT_APP_API_URL=http://localhost:5000
REACT_APP_SOCKET_URL=http://localhost:5000
"@ | Out-File -FilePath ".env" -Encoding UTF8
    Write-Host "✓ Frontend .env file created" -ForegroundColor Green
} else {
    Write-Host "✓ Frontend .env file already exists" -ForegroundColor Green
}

# Go back to root
Set-Location ..

Write-Host ""
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Installation Complete!" -ForegroundColor Green
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Next Steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Start Backend Server:" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Cyan
Write-Host "   npm start" -ForegroundColor Cyan
Write-Host ""
Write-Host "2. Start Frontend Dashboard (new terminal):" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Cyan
Write-Host "   npm start" -ForegroundColor Cyan
Write-Host ""
Write-Host "3. Open Browser:" -ForegroundColor White
Write-Host "   http://localhost:3000" -ForegroundColor Cyan
Write-Host ""
Write-Host "For detailed setup instructions, see QUICK_START.md" -ForegroundColor Yellow
Write-Host ""

# Get local IP for multi-laptop setup
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host "Network Information (for multi-laptop setup)" -ForegroundColor Cyan
Write-Host "=========================================" -ForegroundColor Cyan
Write-Host ""

$ipAddresses = Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike "127.*" -and $_.PrefixOrigin -eq "Dhcp" }

if ($ipAddresses) {
    foreach ($ip in $ipAddresses) {
        Write-Host "Local IP Address: $($ip.IPAddress)" -ForegroundColor Green
        Write-Host "Share this IP with signal laptop operators" -ForegroundColor Yellow
    }
} else {
    Write-Host "Could not detect network IP automatically" -ForegroundColor Yellow
    Write-Host "Run 'ipconfig' to find your IPv4 address" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Setup complete! Ready to start your Smart Traffic System 🚦" -ForegroundColor Green
