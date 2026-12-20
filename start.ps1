<#
.SYNOPSIS
    Starts the Food RAG System (MongoDB check, FastAPI Backend, and Next.js Frontend).
.DESCRIPTION
    Launches Backend (http://localhost:8000) and Frontend (http://localhost:3000)
    in two separate PowerShell windows so logs remain readable and each service can
    be stopped independently with Ctrl+C.
.PARAMETER Reload
    Enable uvicorn --reload for backend development.
.PARAMETER NoBrowser
    Do not automatically open http://localhost:3000 in the default browser.
.EXAMPLE
    .\start.ps1
    .\start.ps1 -Reload
    .\start.ps1 -NoBrowser
#>
[CmdletBinding()]
param(
    [switch]$Reload,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
$ProjectRoot = $PSScriptRoot
$BackendDir  = Join-Path $ProjectRoot "backend"
$FrontendDir = Join-Path $ProjectRoot "frontend"
$VenvPython  = Join-Path $BackendDir "venv\Scripts\python.exe"
$VenvUvicorn = Join-Path $BackendDir "venv\Scripts\uvicorn.exe"
$BackendEnv  = Join-Path $BackendDir ".env"
$FrontendEnv = Join-Path $FrontendDir ".env.local"

function Find-NodeDir {
    $onPath = Get-Command node -ErrorAction SilentlyContinue
    if ($onPath -and $onPath.Source) {
        try {
            $verText = (& $onPath.Source --version 2>$null | Out-String).Trim()
            if ($verText -match '^v(\d+)\.(\d+)\.(\d+)') {
                $ver = [version]("{0}.{1}.{2}" -f $Matches[1], $Matches[2], $Matches[3])
                if ($ver -ge [version]"20.9.0") {
                    return Split-Path -Parent $onPath.Source
                }
            }
        } catch {}
    }

    $candidates = @(
        "C:\Program Files\nodejs",
        "F:\laragon\bin\nodejs\node-v20"
    )
    $laragonNodeRoot = "F:\laragon\bin\nodejs"
    if (Test-Path -LiteralPath $laragonNodeRoot -ErrorAction SilentlyContinue) {
        Get-ChildItem -Path $laragonNodeRoot -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending | ForEach-Object {
            $candidates += $_.FullName
        }
    }
    foreach ($dir in $candidates) {
        $exe = Join-Path $dir "node.exe"
        if (Test-Path -LiteralPath $exe -ErrorAction SilentlyContinue) {
            try {
                $verText = (& $exe --version 2>$null | Out-String).Trim()
                if ($verText -match '^v(\d+)\.(\d+)\.(\d+)') {
                    $ver = [version]("{0}.{1}.{2}" -f $Matches[1], $Matches[2], $Matches[3])
                    if ($ver -ge [version]"20.9.0") {
                        return $dir
                    }
                }
            } catch {}
        }
    }
    return $null
}

function Test-TcpPort {
    param([string]$HostName = "127.0.0.1", [int]$Port = 27017, [int]$TimeoutMs = 1500)
    try {
        $client = New-Object System.Net.Sockets.TcpClient
        $ar = $client.BeginConnect($HostName, $Port, $null, $null)
        $connected = $ar.AsyncWaitHandle.WaitOne($TimeoutMs, $false)
        if ($connected -and $client.Connected) {
            $client.EndConnect($ar)
            $client.Close()
            return $true
        }
        $client.Close()
        return $false
    } catch {
        return $false
    }
}

function Get-EnvValue {
    param([string]$FilePath, [string]$Key)
    if (-not (Test-Path $FilePath)) { return $null }
    $lines = Get-Content -LiteralPath $FilePath -ErrorAction SilentlyContinue
    foreach ($line in $lines) {
        $trimmed = $line.Trim()
        if (-not $trimmed -or $trimmed.StartsWith("#")) { continue }
        if ($trimmed -match ("^" + [regex]::Escape($Key) + "\s*=\s*(.*)$")) {
            return $Matches[1].Trim().Trim('"').Trim("'")
        }
    }
    return $null
}

Write-Host ""
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  Food RAG System - Launcher" -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Cyan

# 1. Pre-flight checks
if (-not (Test-Path $VenvPython) -or -not (Test-Path $VenvUvicorn)) {
    Write-Host "[ERROR] backend\venv is missing. Run .\setup.ps1 first." -ForegroundColor Red
    exit 1
}

$nodeDir = Find-NodeDir
if (-not $nodeDir) {
    Write-Host "[ERROR] Node.js >= 20.9.0 not found. Run .\setup.ps1 first." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path (Join-Path $FrontendDir "node_modules"))) {
    Write-Host "[ERROR] frontend\node_modules is missing. Run .\setup.ps1 first." -ForegroundColor Red
    exit 1
}

if (-not (Test-Path $BackendEnv) -or -not (Test-Path $FrontendEnv)) {
    Write-Host "[ERROR] Missing backend\.env or frontend\.env.local. Run .\setup.ps1 first." -ForegroundColor Red
    exit 1
}

$apiKey = Get-EnvValue -FilePath $BackendEnv -Key "GOOGLE_API_KEY"
if (-not $apiKey -or $apiKey -eq "your_google_api_key_here") {
    Write-Host "[WARN] GOOGLE_API_KEY in backend\.env is missing or placeholder. AI features will not work." -ForegroundColor Yellow
}

# 2. Ensure MongoDB is running (if local)
$mongoUri = Get-EnvValue -FilePath $BackendEnv -Key "MONGO_URI"
if (-not $mongoUri) { $mongoUri = "mongodb://localhost:27017/" }
if ($mongoUri -match "localhost|127\.0\.0\.1") {
    if (-not (Test-TcpPort -HostName "127.0.0.1" -Port 27017)) {
        $mongoSvc = Get-Service -Name "MongoDB" -ErrorAction SilentlyContinue
        if ($mongoSvc) {
            Write-Host "[INFO] Starting MongoDB service..." -ForegroundColor Yellow
            try {
                Start-Service -Name "MongoDB" -ErrorAction Stop
                Start-Sleep -Seconds 2
            } catch {
                Write-Host "[WARN] Could not start MongoDB service (Admin rights may be required). Run: Start-Service MongoDB" -ForegroundColor Yellow
            }
        } else {
            Write-Host "[WARN] MongoDB is not reachable at localhost:27017. Backend startup may fail." -ForegroundColor Yellow
        }
    } else {
        Write-Host "[OK] MongoDB is running at localhost:27017." -ForegroundColor Green
    }
} else {
    Write-Host "[INFO] Using remote MongoDB URI." -ForegroundColor Cyan
}

# 3. Check if ports are already in use
$backendRunning  = Test-TcpPort -HostName "127.0.0.1" -Port 8000 -TimeoutMs 500
$frontendRunning = Test-TcpPort -HostName "127.0.0.1" -Port 3000 -TimeoutMs 500

# 4. Launch Backend
if ($backendRunning) {
    Write-Host "[WARN] Port 8000 is already in use. Skipping backend launch." -ForegroundColor Yellow
} else {
    Write-Host "[INFO] Starting FastAPI Backend on http://localhost:8000 ..." -ForegroundColor Cyan
    $reloadFlag = if ($Reload) { " --reload" } else { "" }
    $backendCmd = "`$Host.UI.RawUI.WindowTitle = 'FoodRAG Backend (8000)'; `$env:PYTHONUTF8='1'; Set-Location -LiteralPath '$BackendDir'; & '$VenvUvicorn' main:app --host 0.0.0.0 --port 8000$reloadFlag"
    Start-Process powershell.exe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $backendCmd | Out-Null
}

# 5. Launch Frontend
if ($frontendRunning) {
    Write-Host "[WARN] Port 3000 is already in use. Skipping frontend launch." -ForegroundColor Yellow
} else {
    Write-Host "[INFO] Starting Next.js Frontend on http://localhost:3000 ..." -ForegroundColor Cyan
    $npmCmd = Join-Path $nodeDir "npm.cmd"
    if (-not (Test-Path $npmCmd)) { $npmCmd = "npm" }
    $frontendCmd = "`$Host.UI.RawUI.WindowTitle = 'FoodRAG Frontend (3000)'; `$env:Path = '$nodeDir;' + `$env:Path; Set-Location -LiteralPath '$FrontendDir'; & '$npmCmd' run dev"
    Start-Process powershell.exe -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $frontendCmd | Out-Null
}

# 6. Wait briefly for Backend and Frontend to come up
Write-Host ""
Write-Host "Waiting for services to initialize (backend warms up RAG index)..." -ForegroundColor Cyan
$backendReady = $backendRunning
$frontendReady = $frontendRunning
for ($i = 0; $i -lt 30; $i++) {
    if (-not $backendReady)  { $backendReady  = Test-TcpPort -HostName "127.0.0.1" -Port 8000 -TimeoutMs 500 }
    if (-not $frontendReady) { $frontendReady = Test-TcpPort -HostName "127.0.0.1" -Port 3000 -TimeoutMs 500 }
    if ($backendReady -and $frontendReady) { break }
    Start-Sleep -Seconds 1
}

Write-Host ""
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  Food RAG System Status" -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host ("  Frontend : http://localhost:3000      [{0}]" -f ($(if ($frontendReady) { "READY" } else { "STARTING..." }))) -ForegroundColor ($(if ($frontendReady) { "Green" } else { "Yellow" }))
Write-Host ("  Backend  : http://localhost:8000      [{0}]" -f ($(if ($backendReady)  { "READY" } else { "STARTING..." }))) -ForegroundColor ($(if ($backendReady)  { "Green" } else { "Yellow" }))
Write-Host "  API Docs : http://localhost:8000/docs" -ForegroundColor Cyan
Write-Host ""
Write-Host "Close the two opened PowerShell windows (or press Ctrl+C inside them) to stop the servers." -ForegroundColor Gray

if (-not $NoBrowser -and $frontendReady) {
    Start-Process "http://localhost:3000"
}
