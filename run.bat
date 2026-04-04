@echo off
cd /d %~dp0

echo ============================================
echo   GST Reconciliation - Dev Server Launcher
echo ============================================
echo.

set /p CREATE_VENV="Create a new virtual environment? (y/n): "

if /i "%CREATE_VENV%"=="y" (
    echo.
    echo [1/4] Creating new virtual environment...
    if exist venv (
        echo       Removing existing venv...
        rmdir /s /q venv
    )
    python -m venv venv
    if errorlevel 1 (
        echo ERROR: Failed to create virtual environment. Is Python installed?
        pause
        exit /b 1
    )
    echo       Done.
) else (
    echo.
    echo [1/4] Skipping venv creation.
    if not exist venv (
        echo ERROR: No venv found. Re-run and choose 'y' to create one.
        pause
        exit /b 1
    )
)

echo [2/4] Activating virtual environment...
call venv\Scripts\activate.bat
echo       Done.

echo [3/4] Installing dependencies...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: pip install failed.
    pause
    exit /b 1
)
echo       Done.

echo [4/4] Starting FastAPI dev server on http://localhost:8000 ...
echo       Press Ctrl+C to stop.
echo.
uvicorn app.main:app --reload --port 8000
