@echo off
echo ========================================
echo  Starting Analytics Dashboard
echo ========================================
echo.

cd /d "%~dp0Streamlit web app"

echo Starting Streamlit Analytics Dashboard on port 8502...
echo.

streamlit run stream_analytics_dashboard.py --server.port=8502

pause
