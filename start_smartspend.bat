@echo off


cd /d "%~dp0"
if not exist backend\.venv\Scripts\python.exe (echo Run setup_windows.bat first & pause & exit /b 1)
if not exist frontend\node_modules (echo Run setup_windows.bat first & pause & exit /b 1)
start "SmartSpend Backend" cmd /k "cd /d "%~dp0backend" && .venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000"
timeout /t 3 /nobreak >nul
start "SmartSpend Frontend" cmd /k "cd /d "%~dp0frontend" && npm run dev"
timeout /t 3 /nobreak >nul
start http://localhost:3000
