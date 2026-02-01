@echo off
echo 🏥 Rural AI Symptom Checker - Complete Project Launcher
echo =========================================================
echo.
echo This script will:
echo • Check Python installation
echo • Navigate to project directory
echo • Start the backend server (FastAPI)
echo • Start the frontend server (HTTP)
echo • Open the application in your browser
echo • Monitor both servers
echo.
echo Press any key to start the project...
pause > nul
echo.
echo 🚀 Starting project...
echo.

REM Navigate to project directory
cd /d "%~dp0"

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python is available
echo.

REM Check if start_project.py exists
if not exist "start_project.py" (
    echo ❌ start_project.py not found in current directory
    echo Please ensure you're in the correct project folder
    pause
    exit /b 1
)

echo ✅ Project files found
echo.

REM Start the complete project
echo 🔄 Running project startup script...
python start_project.py

echo.
echo 🛑 Project has stopped.
echo Press any key to exit...
pause > nul