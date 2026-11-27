Set-Location $PSScriptRoot
Write-Host "Starting Smart Car Parking Management System on Localhost..." -ForegroundColor Green
Start-Process "http://127.0.0.1:8000"
& ".\.venv\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000
