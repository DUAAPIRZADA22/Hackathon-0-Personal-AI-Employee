@echo off
REM AI Employee Scheduler - Simple Batch Script
REM This script loads environment variables and runs the AI Employee

cd /d "C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier"

REM Try to find Python
if exist "C:\Users\3TEE\AppData\Local\Python\bin\python.exe" (
    set PYTHON=C:\Users\3TEE\AppData\Local\Python\bin\python.exe
) else (
    set PYTHON=python
)

REM Run AI Employee
"%PYTHON%" "scripts\run_ai_employee.py" --once
