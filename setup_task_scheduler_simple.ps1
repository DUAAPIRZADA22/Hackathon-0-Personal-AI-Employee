# AI Employee - Task Scheduler Setup Script (No Admin Required)
# This script creates a scheduled task that runs as the current user

$ErrorActionPreference = "Stop"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  AI Employee - Task Scheduler Setup (Current User)" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Configuration
$TaskName = "AI Employee"
$ProjectDir = "C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier"
$PythonExe = "$env:LOCALAPPDATA\Python\python.exe"
$ScriptPath = "$ProjectDir\scripts\run_ai_employee.py"

Write-Host "[Configuration]" -ForegroundColor Yellow
Write-Host "  Task Name: $TaskName"
Write-Host "  Project: $ProjectDir"
Write-Host "  Script: $ScriptPath"
Write-Host ""

# Check if files exist
if (-not (Test-Path $ScriptPath)) {
    Write-Host "ERROR: Script not found: $ScriptPath" -ForegroundColor Red
    exit 1
}

# Delete existing task if it exists
Write-Host "[Step 1/4] Removing existing task (if any)..." -ForegroundColor Yellow
try {
    Unregister-ScheduledTask -TaskName $TaskName -ErrorAction SilentlyContinue -Confirm:$false
    Write-Host "  -> Done (or didn't exist)" -ForegroundColor Green
} catch {
    Write-Host "  -> No existing task found" -ForegroundColor Gray
}

# Create the scheduled task action
Write-Host "[Step 2/4] Creating task action..." -ForegroundColor Yellow
$Action = New-ScheduledTaskAction -Execute $PythonExe -Argument "scripts\run_ai_employee.py --once" -WorkingDirectory $ProjectDir
Write-Host "  -> Done" -ForegroundColor Green

# Create the trigger (once, repeating every 5 minutes indefinitely)
Write-Host "[Step 3/4] Creating task trigger (every 5 minutes)..." -ForegroundColor Yellow
$Trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration (New-TimeSpan -Days 365)
Write-Host "  -> Done" -ForegroundColor Green

# Create task settings
Write-Host "[Step 4/4] Creating task settings..." -ForegroundColor Yellow
$Settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -Disable

# Register the scheduled task (as current user)
Write-Host ""
Write-Host "[Registering Task]" -ForegroundColor Yellow
Register-ScheduledTask -TaskName $TaskName -Action $Action -Trigger $Trigger -Settings $Settings | Out-Null
Write-Host "  -> Task registered successfully!" -ForegroundColor Green

# Enable the task
Enable-ScheduledTask -TaskName $TaskName | Out-Null
Write-Host "  -> Task enabled!" -ForegroundColor Green

# Verify task was created
Write-Host ""
Write-Host "[Verification]" -ForegroundColor Yellow
$Task = Get-ScheduledTask -TaskName $TaskName
if ($Task) {
    Write-Host "  Task Name: " -NoNewline -ForegroundColor Gray
    Write-Host $Task.TaskName -ForegroundColor Green
    Write-Host "  State: " -NoNewline -ForegroundColor Gray
    Write-Host $Task.State -ForegroundColor Green
    Write-Host "  Next Run: " -NoNewline -ForegroundColor Gray
    Write-Host $Task.NextRunTime -ForegroundColor Green
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "The AI Employee will now run every 5 minutes." -ForegroundColor Green
Write-Host ""
Write-Host "IMPORTANT: This task will only run when you are logged in." -ForegroundColor Yellow
Write-Host "To run even when logged out, re-run this script as Administrator." -ForegroundColor Yellow
Write-Host ""
Write-Host "To manually trigger the task:" -ForegroundColor Yellow
Write-Host "  Start-ScheduledTask -TaskName '$TaskName'" -ForegroundColor Gray
Write-Host ""
Write-Host "To view task history:" -ForegroundColor Yellow
Write-Host "  Get-ScheduledTaskInfo -TaskName '$TaskName'" -ForegroundColor Gray
Write-Host ""
Write-Host "To test the AI Employee right now:" -ForegroundColor Yellow
Write-Host "  python scripts\run_ai_employee.py --once" -ForegroundColor Gray
Write-Host ""
