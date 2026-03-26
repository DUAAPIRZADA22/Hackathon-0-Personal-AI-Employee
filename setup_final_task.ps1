$ErrorActionPreference = "Stop"

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  AI Employee - Final Task Scheduler Setup" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

# Remove old task
Write-Host "Removing old task..." -ForegroundColor Yellow
try {
    Unregister-ScheduledTask -TaskName "AI Employee" -Confirm:$false -ErrorAction Stop
} catch {
    Write-Host "  No existing task" -ForegroundColor Gray
}

# Create task using batch file
Write-Host "Creating new task using batch file..." -ForegroundColor Yellow
$action = New-ScheduledTaskAction -Execute "C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier\run_ai_employee_simple.bat" -WorkingDirectory "C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier"

$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration (New-TimeSpan -Days 365)

$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

Register-ScheduledTask -TaskName "AI Employee" -Action $action -Trigger $trigger -Settings $settings
Enable-ScheduledTask -TaskName "AI Employee"

Write-Host "  -> Task created!" -ForegroundColor Green

# Test the task
Write-Host ""
Write-Host "Testing task..." -ForegroundColor Yellow
Start-ScheduledTask -TaskName "AI Employee"
Start-Sleep -Seconds 10

$info = Get-ScheduledTaskInfo -TaskName "AI Employee"
Write-Host "  Last Run: $($info.LastRunTime)" -ForegroundColor Gray
Write-Host "  Result: $($info.LastTaskResult)" -ForegroundColor Gray

if ($info.LastTaskResult -eq 0) {
    Write-Host "  -> Task ran successfully!" -ForegroundColor Green
} else {
    Write-Host "  -> Task had error code $($info.LastTaskResult)" -ForegroundColor Yellow
    Write-Host "  Checking task history..." -ForegroundColor Yellow
    Write-Host "  You can view the full log in Event Viewer -> Applications and Services Logs -> Microsoft -> Windows -> TaskScheduler -> Operational" -ForegroundColor Gray
}

Write-Host ""
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Green
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "The AI Employee will now run every 5 minutes." -ForegroundColor Green
Write-Host ""
Write-Host "To view the task:" -ForegroundColor Yellow
Write-Host "  Get-ScheduledTask -TaskName 'AI Employee'" -ForegroundColor Gray
Write-Host ""
Write-Host "To run manually:" -ForegroundColor Yellow
Write-Host "  C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier\run_ai_employee_simple.bat" -ForegroundColor Gray
Write-Host ""
Write-Host "To delete the task:" -ForegroundColor Yellow
Write-Host "  Unregister-ScheduledTask -TaskName 'AI Employee' -Confirm:`$false" -ForegroundColor Gray
Write-Host ""
