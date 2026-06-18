@echo off
cd /d "%~dp0"
echo.
echo   English Tutor AI
echo   ===============
echo.
echo   Starting server...
echo   Opening http://localhost:8000
echo.
start "" http://localhost:8000
python server.py
pause
