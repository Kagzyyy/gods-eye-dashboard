@echo off
echo Starting God's Eye Dashboard...

REM Start backend in new terminal
start "GOD'S EYE Backend" cmd /k "cd /d %~dp0backend && pip install -r requirements.txt && python main.py"

REM Wait a moment for backend to init
timeout /t 3

REM Start frontend in new terminal
start "GOD'S EYE Frontend" cmd /k "cd /d %~dp0frontend && npm install && npm run dev"

echo.
echo Backend: http://localhost:8000
echo Frontend: http://localhost:5173
echo.
pause
