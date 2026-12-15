@echo off
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python is not installed. Install it from https://www.python.org/downloads/
    echo and tick "Add python.exe to PATH" during installation.
    pause
    exit /b 1
)

if not exist venv (
    echo Creating the virtual environment...
    python -m venv venv
)

call venv\Scripts\activate.bat
echo Installing requirements...
pip install -r requirements.txt

echo Starting FastAPI backend on port 8000...
start "FastAPI Backend" cmd /k "call venv\Scripts\activate.bat && uvicorn backend.main:app --port 8000"

echo Starting Flask frontend on port 5000...
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:5000"
python app.py
pause
