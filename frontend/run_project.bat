@echo off
echo Starting Stampede Prevention Project...

:: Start backend
echo Starting backend...
start cmd /k "cd backend && .venv\Scripts\activate && python server.py"

:: Wait 3 seconds so backend loads
timeout /t 3 >nul

:: Start frontend
echo Starting frontend server...
start cmd /k "cd frontend && python -m http.server 8080"

:: Open browser automatically
timeout /t 2 >nul
start http://localhost:8080

echo All systems running!
pause
