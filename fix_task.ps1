$ErrorActionPreference = "Stop"

# Remove old task
Write-Host "Removing old task..."
try {
    Unregister-ScheduledTask -TaskName "AI Employee" -Confirm:$false -ErrorAction Stop
    Write-Host "Old task removed"
} catch {
    Write-Host "No existing task to remove"
}

Start-Sleep -Seconds 1

# Create new action with correct Python path
Write-Host "Creating new action..."
$action = New-ScheduledTaskAction -Execute "C:\Users\3TEE\AppData\Local\Python\bin\python.exe" -Argument "scripts\run_ai_employee.py --once" -WorkingDirectory "C:\Users\3TEE\OneDrive\Desktop\hackathon-0\bronze-tier"

# Create trigger (every 5 minutes)
Write-Host "Creating trigger..."
$trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5) -RepetitionDuration (New-TimeSpan -Days 365)

# Create settings
Write-Host "Creating settings..."
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

# Register task
Write-Host "Registering task..."
Register-ScheduledTask -TaskName "AI Employee" -Action $action -Trigger $trigger -Settings $settings
Enable-ScheduledTask -TaskName "AI Employee"

Write-Host ""
Write-Host "Task created successfully!"
Write-Host ""
Write-Host "Task Details:"
Get-ScheduledTask -TaskName "AI Employee" | Format-List TaskName, State, NextRunTime
