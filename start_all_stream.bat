@echo off
echo ============================================================
echo Football Analytics - Stream-Based System
echo ============================================================
echo.
echo Starting both Node.js Stream Server and Streamlit App...
echo.
echo This will open TWO windows:
echo   1. Node.js Stream Server (port 3000)
echo   2. Streamlit Detection App (port 8501)
echo.
echo ============================================================

REM Start Node.js server in a new window
start "Football Analytics - Stream Server" cmd /k "cd /d "%~dp0streamVideo" && npm start"

REM Wait a few seconds for the server to start
timeout /t 5 /nobreak

REM Start Streamlit app in a new window
start "Football Analytics - Streamlit App" cmd /k "cd /d "%~dp0Streamlit web app" && streamlit run stream_main.py"

echo.
echo ============================================================
echo Both services are starting...
echo ============================================================
echo.
echo  Node.js Server:  http://localhost:3000
echo  Streamlit App:   http://localhost:8501
echo.
echo ============================================================
echo.
echo Press any key to close this window (services will continue)...
pause >nul
