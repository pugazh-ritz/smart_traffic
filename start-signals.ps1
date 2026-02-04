# Start both signal simulators in separate windows

Write-Host "Starting Signal Node Simulators..." -ForegroundColor Cyan
Write-Host ""

# Start Signal A in new window
Write-Host "Starting Signal A..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; node signal-simulator-A.js"

Start-Sleep -Seconds 1

# Start Signal B in new window
Write-Host "Starting Signal B..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD'; node signal-simulator-B.js"

Write-Host ""
Write-Host "Signal simulators started in separate windows" -ForegroundColor Cyan
Write-Host ""
Write-Host "To stop them, close the individual PowerShell windows or press Ctrl+C in each" -ForegroundColor Yellow
