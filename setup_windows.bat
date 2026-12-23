@echo off
cd /d "%~dp0"
where py >nul 2>nul || (echo Install Python 3.11+ from https://python.org & pause & exit /b 1)
where node >nul 2>nul || (echo Install Node.js 20+ from https://nodejs.org & pause & exit /b 1)
if not exist backend\.venv py -3 -m venv backend\.venv
backend\.venv\Scripts\python.exe -m pip install --upgrade pip
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
if not exist backend\.env copy backend\.env.example backend\.env
cd frontend
call npm install
if errorlevel 1 (echo npm install failed & pause & exit /b 1)
if not exist .env.local copy .env.local.example .env.local
cd ..
echo Setup completed. Run start_smartspend.bat
pause
