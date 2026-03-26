@echo off
REM AI Employee - Windows Task Scheduler Script
REM This script runs the AI Employee for a single cycle

setlocal EnableDelayedExpansion

REM Set project directory
set PROJECT_DIR=C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier

REM Change to project directory
cd /d "%PROJECT_DIR%"

REM Load environment variables
if exist .env (
    for /f "tokens=*" %%a in ('type .env ^| findstr /v "^#" ^| findstr "="') do (
        set %%a
    )
)

REM Run AI Employee once
"%LocalAppData%\Python\python.exe" scripts\run_ai_employee.py --once

endlocal
