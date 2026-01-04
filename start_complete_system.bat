@echo off
echo ========================================
echo  Football Analytics - Complete System
echo ========================================
echo.
echo Starting all services:
echo  1. Stream Server (Node.js) - Port 3000
echo  2. Main Detection App (Streamlit) - Port 8501  
echo  3. Analytics Dashboard (Streamlit) - Port 8502
echo.
echo ========================================
echo.

REM Start Stream Server
echo [1/3] Starting Stream Server...
cd /d "%~dp0streamVideo"
start "Stream Server" cmd /k "node stream_server.js"
timeout /t 2 /nobreak >nul

REM Start Main Streamlit App
echo [2/3] Starting Main Detection App...
cd /d "%~dp0Streamlit web app"
start "Streamlit Detection" cmd /k "streamlit run stream_main.py --server.port=8501"
timeout /t 2 /nobreak >nul

REM Start Analytics Dashboard
echo [3/3] Starting Analytics Dashboard...
cd /d "%~dp0Streamlit web app"
start "Analytics Dashboard" cmd /k "streamlit run stream_analytics_dashboard.py --server.port=8502"

echo.
echo ========================================
echo  All services started successfully!
echo ========================================
echo.
echo  Access the applications at:
echo   - Stream Server API: http://localhost:3000
echo   - Detection App: http://localhost:8501
echo   - Analytics Dashboard: http://localhost:8502
echo.
echo  Press any key to exit...
echo ========================================

pause >nul
