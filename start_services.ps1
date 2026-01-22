<#
Knowledge Base System Startup Script (PowerShell Version)
This script starts both backend and frontend services
#>

# Function to write colored text
function Write-Color($Text, $Color = 'White') {
    $OriginalColor = $Host.UI.RawUI.ForegroundColor
    $Host.UI.RawUI.ForegroundColor = $Color
    Write-Host $Text
    $Host.UI.RawUI.ForegroundColor = $OriginalColor
}

# Display welcome message
Write-Color "====================" "Cyan"
Write-Color "Knowledge Base System" "Cyan"
Write-Color "====================" "Cyan"

# Check if Python is installed
try {
    $pythonVersion = python --version 2>&1
    Write-Color "Python version detected: $pythonVersion" "Green"
} catch {
    Write-Color "Error: Python not detected. Please install Python 3.12+" "Red"
    Read-Host "Press Enter to exit..."
    exit 1
}

# Check if Node.js is installed
try {
    $nodeVersion = node --version 2>&1
    Write-Color "Node.js version detected: $nodeVersion" "Green"
} catch {
    Write-Color "Error: Node.js not detected. Please install Node.js" "Red"
    Read-Host "Press Enter to exit..."
    exit 1
}

# Start backend service
Write-Color "`n1. Starting backend service..." "Yellow"
try {
    # Open new PowerShell window for backend
    $backendScript = {
        cd backend
        ..\.venv\Scripts\Activate.ps1
        python main.py
    }
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendScript
    Write-Color "Backend service started at: http://localhost:8000" "Green"
} catch {
    Write-Color "Failed to start backend: $($_.Exception.Message)" "Red"
}

# Wait for backend to start
Start-Sleep -Seconds 2

# Start frontend service
Write-Color "`n2. Starting frontend service..." "Yellow"
try {
    # Open new PowerShell window for frontend
    $frontendScript = {
        cd frontend
        npm run dev
    }
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendScript
    Write-Color "Frontend service started at: http://localhost:5174 (or other available port)" "Green"
} catch {
    Write-Color "Failed to start frontend: $($_.Exception.Message)" "Red"
}

# Wait for frontend to start
Start-Sleep -Seconds 2

# Display completion message
Write-Color "`n====================" "Cyan"
Write-Color "Services started successfully!" "Cyan"
Write-Color "====================" "Cyan"
Write-Color "Backend: http://localhost:8000" "White"
Write-Color "Frontend: http://localhost:5174 (or other available port)" "White"
Write-Color "`nPlease open the frontend URL in your browser to use the system." "White"
Write-Color "`nPress Enter to close this window..." "White"
Read-Host