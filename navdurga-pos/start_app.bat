@echo off
title Navdurga POS - Startup
cd /d "C:\backup\navdurga-pos"

echo ========================================================
echo Starting Navdurga Selection POS & Inventory System
echo ========================================================

tasklist /FI "IMAGENAME eq mysqld.exe" 2>NUL | find /I /N "mysqld.exe">NUL
if "%ERRORLEVEL%"=="0" (
    echo [OK] MySQL Server is already running.
) else (
    echo [*] Starting MySQL Server...
    start "" /B "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysqld.exe" --defaults-file="C:\ProgramData\MySQL\MySQL Server 8.0\my.ini"
    timeout /t 3 /nobreak >nul
)

echo [*] Starting Web Application...
start "" "http://127.0.0.1:5000"
"C:\backup\navdurga-pos\venv\Scripts\python.exe" run.py

pause
