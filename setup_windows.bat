@echo off
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo ==================================================
echo   Student Success Intelligence System - Setup
echo ==================================================
echo.

REM 1. Locate Python 3.10+
set "PYTHON_CMD="
where python >nul 2>nul
if %ERRORLEVEL%==0 (
    set "PYTHON_CMD=python"
) else (
    where py >nul 2>nul
    if %ERRORLEVEL%==0 (
        set "PYTHON_CMD=py -3"
    )
)

if "%PYTHON_CMD%"=="" (
    echo [ERROR] Python 3.10 or newer was not found in PATH.
    echo Please install Python from https://www.python.org/downloads/
    echo and check "Add Python to PATH" during installation.
    pause
    exit /b 1
)

for /f "tokens=*" %%v in ('%PYTHON_CMD% --version') do set "PY_VER=%%v"
echo [OK] Found %PY_VER%

REM 2. Create virtual environment
if not exist ".venv" (
    echo [1/4] Creating virtual environment ^(.venv^)...
    %PYTHON_CMD% -m venv .venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
) else (
    echo [1/4] Virtual environment ^(.venv^) already exists.
)

REM 3. Activate virtual environment and install requirements
echo [2/4] Activating virtual environment and installing dependencies...
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies from requirements.txt.
    pause
    exit /b 1
)

REM 4. Create .env from .env.example if missing
echo [3/4] Checking environment configuration...
if not exist ".env" if exist ".env.example" (
    copy .env.example .env >nul
    echo [OK] Created .env from .env.example
)

REM 5. Initialize SQLite database
echo [4/4] Initializing SQLite database...
python -c "from database.db import init_db; init_db(); print('[OK] Database initialized successfully.')"
if errorlevel 1 (
    echo [ERROR] Database initialization failed.
    pause
    exit /b 1
)

echo.
echo ==================================================
echo   Setup Complete! Project is ready to run.
echo   Double-click start.bat or run: streamlit run app.py
echo ==================================================
echo.
pause
endlocal
