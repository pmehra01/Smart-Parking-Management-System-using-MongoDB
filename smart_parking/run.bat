@echo off
title Smart Car Parking System (MongoDB)
cd /d "%~dp0"
echo ==========================================================
echo   Starting Smart Car Parking Management System on Localhost
echo ==========================================================
echo Server URL: http://127.0.0.1:8000
start http://127.0.0.1:8000
".venv\Scripts\python.exe" -m uvicorn main:app --host 127.0.0.1 --port 8000
pause
