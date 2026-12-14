@echo off
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo Python is not installed. Install Python and tick "Add python.exe to PATH".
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

echo Starting the FastAPI backend...
start "" cmd /c "timeout /t 3 >nul & start http://127.0.0.1:8000/docs"
python -m uvicorn main:app --reload
pause
