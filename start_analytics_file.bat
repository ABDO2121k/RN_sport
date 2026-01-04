@echo off
echo ========================================
echo  Starting File-Based Analytics Dashboard
echo ========================================
echo.

cd /d "%~dp0Streamlit web app"

echo Starting Analytics Dashboard with Player Names...
echo Access at: http://localhost:8503
echo.

streamlit run analytics_main.py --server.port=8503

pause
