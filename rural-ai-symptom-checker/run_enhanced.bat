@echo off
echo 🏥 Rural AI Symptom Checker - Enhanced Project Launcher
echo =========================================================
echo.
echo This launcher provides:
echo • Automatic Python and dependency checks
echo • Server health monitoring
echo • Automatic browser opening
echo • Error handling and recovery
echo.
echo Press any key to start the project...
pause > nul
echo.
echo 🚀 Starting project...
echo.

REM Navigate to project directory
cd /d "%~dp0"

REM Enhanced Python check with version info
echo 🔍 Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    echo.
    echo Alternative: Install Python via Microsoft Store
    pause
    exit /b 1
)

REM Get Python version
for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo ✅ %PYTHON_VERSION% found
echo.

REM Check if start_project.py exists
if not exist "start_project.py" (
    echo ❌ start_project.py not found in current directory
    echo Current directory: %cd%
    echo Please ensure you're in the correct project folder
    pause
    exit /b 1
)

REM Check backend requirements
echo 📋 Checking backend requirements...
if exist "backend\requirements.txt" (
    echo ✅ Backend requirements file found
) else (
    echo ⚠️  Backend requirements.txt not found
)

REM Check frontend files
echo 📋 Checking frontend files...
if exist "frontend\index.html" (
    echo ✅ Frontend files found
) else (
    echo ❌ Frontend files not found
    pause
    exit /b 1
)

echo.
echo 🎯 All checks passed!
echo.

REM Display project information
echo 📊 Project Information:
echo   • Backend: FastAPI (Port 8000)
echo   • Frontend: HTTP Server (Port 8080)
echo   • Browser: Will open automatically
echo   • Features: Patient/Doctor Auth, AI Symptom Checker, Session Management
echo.

REM Start the complete project
echo 🔄 Running project startup script...
echo.
echo ⚠️  To stop the project, press Ctrl+C in this window
echo.

python start_project.py

echo.
echo 🛑 Project has stopped.
echo.
echo 💡 Tips:
echo   • Check server logs above for any issues
echo   • Ensure ports 8000 and 8080 are available
echo   • Visit http://localhost:8080/login.html if browser didn't open
echo.
echo Press any key to exit...
pause > nul