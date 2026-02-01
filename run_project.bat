@echo off
echo 🏥 Rural AI Symptom Checker - Master Project Launcher
echo =========================================================
echo.
echo This master launcher will:
echo • Navigate to your project directory
echo • Check Python installation
echo • Start the complete project
echo • Open in your browser automatically
echo.
echo Press any key to start the project...
pause > nul
echo.
echo 🚀 Starting project...
echo.

REM Navigate to the rural-ai-symptom-checker directory
cd /d "%~dp0\rural-ai-symptom-checker"

REM Check if we're in the right directory
if not exist "start_project.py" (
    echo ❌ Project directory not found!
    echo Looking for: %cd%\start_project.py
    echo.
    echo Please ensure this batch file is in the correct location:
    echo c:\Users\GAJJELI AKSHITHA\OneDrive\Desktop\project-2026\
    pause
    exit /b 1
)

REM Check if Python is available
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python is available
echo ✅ Project directory found
echo.

REM Start the complete project
echo 🔄 Running project startup script...
python start_project.py

echo.
echo 🛑 Project has stopped.
echo Press any key to exit...
pause > nul