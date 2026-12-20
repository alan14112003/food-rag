<#
.SYNOPSIS
    Checks and installs all prerequisites and dependencies for Food RAG System on Windows.
.DESCRIPTION
    Idempotent setup script compatible with Windows PowerShell 5.1+:
      - Checks/installs Git (optional), Node.js >= 20.9.0, Python >= 3.10 (prefers 3.11), and MongoDB Server.
      - Creates backend\venv and installs Python dependencies from backend\requirements.txt.
      - Installs frontend npm packages in frontend\.
      - Creates backend\.env and frontend\.env.local from *.env.example if missing.
      - Verifies data files (cleaned_food_recipes.csv, Food_Images\, recipe_index.faiss) and MongoDB data count.
.PARAMETER SkipInstall
    Only check environment and dependencies without installing or modifying anything.
.PARAMETER Force
    Force reinstall of Python and npm packages even if already present.
.EXAMPLE
    .\setup.ps1
    .\setup.ps1 -SkipInstall
    .\setup.ps1 -Force
#>
[CmdletBinding()]
param(
    [switch]$SkipInstall,
    [switch]$Force
)

$ErrorActionPreference = "Continue"
$ProjectRoot = $PSScriptRoot
$BackendDir  = Join-Path $ProjectRoot "backend"
$FrontendDir = Join-Path $ProjectRoot "frontend"
$VenvDir     = Join-Path $BackendDir "venv"
$VenvPython  = Join-Path $VenvDir "Scripts\python.exe"
$VenvPip     = Join-Path $VenvDir "Scripts\pip.exe"

$Summary = New-Object System.Collections.Generic.List[object]

function Add-Result {
    param([string]$Item, [string]$Status, [string]$Detail)
    $Summary.Add([PSCustomObject]@{
        Component = $Item
        Status    = $Status
        Detail    = $Detail
    })
    $color = "White"
    switch ($Status) {
        "OK"   { $color = "Green" }
        "WARN" { $color = "Yellow" }
        "FAIL" { $color = "Red" }
    }
    Write-Host ("[{0}] {1}: {2}" -f $Status, $Item, $Detail) -ForegroundColor $color
}

function Refresh-Path {
    $machinePath = [System.Environment]::GetEnvironmentVariable("Path", "Machine")
    $userPath    = [System.Environment]::GetEnvironmentVariable("Path", "User")
    $combined    = @($machinePath, $userPath) | Where-Object { $_ }
    $env:Path    = ($combined -join ";")
}

function Test-Winget {
    $cmd = Get-Command winget -ErrorAction SilentlyContinue
    return ($null -ne $cmd)
}

function Test-IsAdmin {
    $identity  = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = New-Object Security.Principal.WindowsPrincipal($identity)
    return $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
}

function Find-NodeExe {
    $candidates = New-Object System.Collections.Generic.List[string]
    $onPath = Get-Command node -ErrorAction SilentlyContinue
    if ($onPath -and $onPath.Source) { $candidates.Add($onPath.Source) }
    $candidates.Add("C:\Program Files\nodejs\node.exe")
    $candidates.Add("F:\laragon\bin\nodejs\node-v20\node.exe")
    $laragonNodeRoot = "F:\laragon\bin\nodejs"
    if (Test-Path -LiteralPath $laragonNodeRoot -ErrorAction SilentlyContinue) {
        Get-ChildItem -Path $laragonNodeRoot -Directory -ErrorAction SilentlyContinue | Sort-Object Name -Descending | ForEach-Object {
            $exe = Join-Path $_.FullName "node.exe"
            if (Test-Path -LiteralPath $exe -ErrorAction SilentlyContinue) { $candidates.Add($exe) }
        }
    }
    $nvmHome = $env:NVM_HOME
    if ($nvmHome -and (Test-Path -LiteralPath $nvmHome -ErrorAction SilentlyContinue)) {
        Get-ChildItem -Path $nvmHome -Directory -Filter "v*" -ErrorAction SilentlyContinue | Sort-Object Name -Descending | ForEach-Object {
            $exe = Join-Path $_.FullName "node.exe"
            if (Test-Path -LiteralPath $exe -ErrorAction SilentlyContinue) { $candidates.Add($exe) }
        }
    }

    $seen = @{}
    $fallback = $null
    foreach ($exe in $candidates) {
        if (-not $exe -or $seen.ContainsKey($exe)) { continue }
        $seen[$exe] = $true
        if (Test-Path -LiteralPath $exe -ErrorAction SilentlyContinue) {
            try {
                $verText = (& $exe --version 2>$null | Out-String).Trim()
                if ($verText -match '^v(\d+)\.(\d+)\.(\d+)') {
                    $ver = [version]("{0}.{1}.{2}" -f $Matches[1], $Matches[2], $Matches[3])
                    if ($ver -ge [version]"20.9.0") {
                        return [PSCustomObject]@{ Path = $exe; Version = $ver; Text = $verText; Valid = $true }
                    } else {
                        $fallback = [PSCustomObject]@{ Path = $exe; Version = $ver; Text = $verText; Valid = $false }
                    }
                }
            } catch {}
        }
    }
    if ($fallback) { return $fallback }
    return $null
}

function Find-PythonExe {
    $candidates = New-Object System.Collections.Generic.List[object]

    # Prefer py launcher for 3.11 / 3.12 / 3.10
    $pyCmd = Get-Command py -ErrorAction SilentlyContinue
    if ($pyCmd) {
        foreach ($tag in @("-3.11", "-3.12", "-3.10", "-3")) {
            try {
                $p = (& py $tag -c "import sys; print(sys.executable)" 2>$null | Out-String).Trim()
                if ($p -and (Test-Path $p) -and ($p -notmatch "WindowsApps")) {
                    $candidates.Add($p)
                }
            } catch {}
        }
    }

    # Check python on PATH (ignore Windows Store stub)
    $onPath = Get-Command python -ErrorAction SilentlyContinue
    if ($onPath -and $onPath.Source -and ($onPath.Source -notmatch "WindowsApps")) {
        $candidates.Add($onPath.Source)
    }

    # Common install locations
    $knownPaths = @(
        "C:\Python311\python.exe",
        "C:\Python312\python.exe",
        "C:\Python310\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python311\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python312\python.exe",
        "$env:LOCALAPPDATA\Programs\Python\Python310\python.exe",
        "C:\Program Files\Python311\python.exe",
        "C:\Program Files\Python312\python.exe",
        "C:\Program Files\Python310\python.exe",
        "F:\laragon\bin\python\python-3.10\python.exe"
    )
    foreach ($kp in $knownPaths) {
        if ($kp -and (Test-Path -LiteralPath $kp -ErrorAction SilentlyContinue)) { $candidates.Add($kp) }
    }

    $seen = @{}
    $fallback = $null
    foreach ($exe in $candidates) {
        if (-not $exe -or $seen.ContainsKey($exe)) { continue }
        $seen[$exe] = $true
        try {
            $verText = (& $exe --version 2>&1 | Out-String).Trim()
            if ($LASTEXITCODE -eq 0 -and $verText -match 'Python\s+(\d+)\.(\d+)\.(\d+)') {
                $ver = [version]("{0}.{1}.{2}" -f $Matches[1], $Matches[2], $Matches[3])
                if ($ver -ge [version]"3.10.0") {
                    return [PSCustomObject]@{ Path = $exe; Version = $ver; Text = $verText; Valid = $true }
                }
            }
        } catch {}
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
Write-Host "  Food RAG System - Environment Setup & Checker" -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "Project Root: $ProjectRoot"
if ($SkipInstall) { Write-Host "Mode: Check only (-SkipInstall)" -ForegroundColor Yellow }
if ($Force)       { Write-Host "Mode: Force reinstall (-Force)" -ForegroundColor Yellow }
Write-Host ""

$hasWinget = Test-Winget
$isAdmin   = Test-IsAdmin

# ---------------------------------------------------------
# 1. Check / Install Git (optional)
# ---------------------------------------------------------
Write-Host "[1/8] Checking Git..." -ForegroundColor Cyan
$gitCmd = Get-Command git -ErrorAction SilentlyContinue
$gitExe = $null
if ($gitCmd) {
    $gitExe = $gitCmd.Source
} elseif (Test-Path -LiteralPath "C:\Program Files\Git\cmd\git.exe" -ErrorAction SilentlyContinue) {
    $gitExe = "C:\Program Files\Git\cmd\git.exe"
} elseif (Test-Path -LiteralPath "F:\laragon\bin\git\cmd\git.exe" -ErrorAction SilentlyContinue) {
    $gitExe = "F:\laragon\bin\git\cmd\git.exe"
}

if ($gitExe) {
    $gitVer = (& $gitExe --version 2>$null | Out-String).Trim()
    Add-Result "Git" "OK" "$gitVer ($gitExe)"
} elseif (-not $SkipInstall -and $hasWinget) {
    Write-Host "  Installing Git via winget..." -ForegroundColor Yellow
    winget install --id Git.Git -e --accept-package-agreements --accept-source-agreements
    Refresh-Path
    $gitCmd = Get-Command git -ErrorAction SilentlyContinue
    if ($gitCmd) {
        Add-Result "Git" "OK" "Installed via winget"
    } else {
        Add-Result "Git" "WARN" "Install attempted; restart terminal or install from https://git-scm.com"
    }
} else {
    Add-Result "Git" "WARN" "Not found (optional for running; required only for git clone/pull)"
}

# ---------------------------------------------------------
# 2. Check / Install Node.js >= 20.9.0
# ---------------------------------------------------------
Write-Host "[2/8] Checking Node.js (>= 20.9.0 required for Next.js 16)..." -ForegroundColor Cyan
$nodeInfo = Find-NodeExe
if ($nodeInfo -and $nodeInfo.Valid) {
    $nodeDir = Split-Path -Parent $nodeInfo.Path
    if ($env:Path -notlike "*$nodeDir*") { $env:Path = "$nodeDir;$env:Path" }
    Add-Result "Node.js" "OK" "$($nodeInfo.Text) ($($nodeInfo.Path))"
} else {
    $reason = if ($nodeInfo) { "Found $($nodeInfo.Text), but >= v20.9.0 is required" } else { "Not found" }
    if (-not $SkipInstall -and $hasWinget) {
        Write-Host "  $reason. Installing Node.js LTS via winget..." -ForegroundColor Yellow
        winget install --id OpenJS.NodeJS.LTS -e --accept-package-agreements --accept-source-agreements
        Refresh-Path
        $nodeInfo = Find-NodeExe
        if ($nodeInfo -and $nodeInfo.Valid) {
            $nodeDir = Split-Path -Parent $nodeInfo.Path
            if ($env:Path -notlike "*$nodeDir*") { $env:Path = "$nodeDir;$env:Path" }
            Add-Result "Node.js" "OK" "Installed $($nodeInfo.Text) ($($nodeInfo.Path))"
        } else {
            Add-Result "Node.js" "FAIL" "Failed to detect Node.js >= 20.9.0 after install. Restart terminal or install manually from https://nodejs.org"
        }
    } else {
        Add-Result "Node.js" "FAIL" "$reason. Install Node.js 20+ LTS from https://nodejs.org or run setup.ps1 without -SkipInstall"
    }
}

# ---------------------------------------------------------
# 3. Check / Install Python >= 3.10 (prefer 3.11)
# ---------------------------------------------------------
Write-Host "[3/8] Checking Python (>= 3.10 required)..." -ForegroundColor Cyan
$pythonInfo = Find-PythonExe
if ($pythonInfo -and $pythonInfo.Valid) {
    Add-Result "Python" "OK" "$($pythonInfo.Text) ($($pythonInfo.Path))"
} else {
    if (-not $SkipInstall -and $hasWinget) {
        Write-Host "  Python >= 3.10 not found. Installing Python 3.11 via winget..." -ForegroundColor Yellow
        winget install --id Python.Python.3.11 -e --accept-package-agreements --accept-source-agreements
        Refresh-Path
        $pythonInfo = Find-PythonExe
        if ($pythonInfo -and $pythonInfo.Valid) {
            Add-Result "Python" "OK" "Installed $($pythonInfo.Text) ($($pythonInfo.Path))"
        } else {
            Add-Result "Python" "FAIL" "Failed to detect Python after install. Restart terminal or install Python 3.11 from https://www.python.org/downloads/"
        }
    } else {
        Add-Result "Python" "FAIL" "Not found (or only Windows Store stub present). Install Python 3.11 from https://www.python.org/downloads/"
    }
}

# ---------------------------------------------------------
# 4. Check / Install / Start MongoDB
# ---------------------------------------------------------
Write-Host "[4/8] Checking MongoDB..." -ForegroundColor Cyan
$backendEnvPath = Join-Path $BackendDir ".env"
$mongoUri = Get-EnvValue -FilePath $backendEnvPath -Key "MONGO_URI"
if (-not $mongoUri) { $mongoUri = "mongodb://localhost:27017/" }
$isLocalMongo = ($mongoUri -match "localhost|127\.0\.0\.1")

if (-not $isLocalMongo) {
    Add-Result "MongoDB" "OK" "Using remote MONGO_URI from backend\.env"
} else {
    $mongoSvc = Get-Service -Name "MongoDB" -ErrorAction SilentlyContinue
    if (Test-TcpPort -HostName "127.0.0.1" -Port 27017) {
        Add-Result "MongoDB" "OK" "Reachable at localhost:27017"
    } elseif ($mongoSvc) {
        if (-not $SkipInstall) {
            Write-Host "  MongoDB service found ($($mongoSvc.Status)). Attempting to start..." -ForegroundColor Yellow
            try {
                Start-Service -Name "MongoDB" -ErrorAction Stop
                Start-Sleep -Seconds 2
                if (Test-TcpPort -HostName "127.0.0.1" -Port 27017) {
                    Add-Result "MongoDB" "OK" "Started MongoDB Windows service"
                } else {
                    Add-Result "MongoDB" "WARN" "Service started but port 27017 not ready yet"
                }
            } catch {
                Add-Result "MongoDB" "WARN" "Service is stopped. Run PowerShell as Administrator and execute: Start-Service MongoDB"
            }
        } else {
            Add-Result "MongoDB" "WARN" "Service exists but is stopped ($($mongoSvc.Status))"
        }
    } elseif (-not $SkipInstall -and $hasWinget) {
        Write-Host "  MongoDB Server not found. Installing via winget (may prompt for Admin/UAC)..." -ForegroundColor Yellow
        winget install --id MongoDB.Server -e --accept-package-agreements --accept-source-agreements
        Start-Sleep -Seconds 3
        if (Test-TcpPort -HostName "127.0.0.1" -Port 27017) {
            Add-Result "MongoDB" "OK" "Installed and running on localhost:27017"
        } else {
            $mongoSvc = Get-Service -Name "MongoDB" -ErrorAction SilentlyContinue
            if ($mongoSvc) {
                Add-Result "MongoDB" "WARN" "Installed, but service is not running. Start it with: Start-Service MongoDB (Admin)"
            } else {
                Add-Result "MongoDB" "FAIL" "MongoDB install incomplete. Install manually from https://www.mongodb.com/try/download/community or use MongoDB Atlas (set MONGO_URI in backend\.env)"
            }
        }
    } else {
        Add-Result "MongoDB" "FAIL" "Not installed or not running on localhost:27017. Install MongoDB Community Server or configure MONGO_URI (Atlas) in backend\.env"
    }
}

# ---------------------------------------------------------
# 5. Setup Environment Files (.env & .env.local)
# ---------------------------------------------------------
Write-Host "[5/8] Checking environment configuration files..." -ForegroundColor Cyan
$backendEnvExample  = Join-Path $BackendDir ".env.example"
$frontendEnvPath    = Join-Path $FrontendDir ".env.local"
$frontendEnvExample = Join-Path $FrontendDir ".env.example"

if (-not (Test-Path $backendEnvPath)) {
    if (-not $SkipInstall -and (Test-Path $backendEnvExample)) {
        Copy-Item -LiteralPath $backendEnvExample -Destination $backendEnvPath
        Add-Result "backend/.env" "WARN" "Created from .env.example - PLEASE edit GOOGLE_API_KEY and GOOGLE_CLIENT_ID!"
    } else {
        Add-Result "backend/.env" "FAIL" "Missing backend\.env (copy backend\.env.example to backend\.env)"
    }
} else {
    $apiKey = Get-EnvValue -FilePath $backendEnvPath -Key "GOOGLE_API_KEY"
    if (-not $apiKey -or $apiKey -eq "your_google_api_key_here") {
        Add-Result "backend/.env" "WARN" "Exists, but GOOGLE_API_KEY is missing or still placeholder"
    } else {
        Add-Result "backend/.env" "OK" "Configured (GOOGLE_API_KEY present)"
    }
}

if (-not (Test-Path $frontendEnvPath)) {
    if (-not $SkipInstall -and (Test-Path $frontendEnvExample)) {
        Copy-Item -LiteralPath $frontendEnvExample -Destination $frontendEnvPath
        Add-Result "frontend/.env.local" "OK" "Created from .env.example"
    } else {
        Add-Result "frontend/.env.local" "FAIL" "Missing frontend\.env.local (copy frontend\.env.example to frontend\.env.local)"
    }
} else {
    Add-Result "frontend/.env.local" "OK" "Exists"
}

# ---------------------------------------------------------
# 6. Create Backend venv & Install Python Dependencies
# ---------------------------------------------------------
Write-Host "[6/8] Checking Python virtual environment & backend packages..." -ForegroundColor Cyan
$reqPath = Join-Path $BackendDir "requirements.txt"
$venvReady = $false

if (Test-Path $VenvPython) {
    try {
        $vCheck = (& $VenvPython --version 2>&1 | Out-String).Trim()
        if ($LASTEXITCODE -eq 0 -and $vCheck -match "Python") {
            $venvReady = $true
        }
    } catch {}
}

if (-not $venvReady) {
    if ($SkipInstall) {
        Add-Result "Backend venv" "FAIL" "Missing or broken backend\venv"
    } elseif (-not $pythonInfo -or -not $pythonInfo.Valid) {
        Add-Result "Backend venv" "FAIL" "Cannot create venv because valid Python >= 3.10 was not found"
    } else {
        if (Test-Path $VenvDir) {
            Write-Host "  Removing broken backend\venv..." -ForegroundColor Yellow
            Remove-Item -LiteralPath $VenvDir -Recurse -Force
        }
        Write-Host "  Creating virtual environment at backend\venv..." -ForegroundColor Yellow
        & $pythonInfo.Path -m venv $VenvDir
        if ($LASTEXITCODE -eq 0 -and (Test-Path $VenvPython)) {
            $venvReady = $true
            Add-Result "Backend venv" "OK" "Created backend\venv"
        } else {
            Add-Result "Backend venv" "FAIL" "Failed to create backend\venv"
        }
    }
} else {
    Add-Result "Backend venv" "OK" "Exists and valid"
}

if ($venvReady) {
    $env:PYTHONUTF8 = "1"
    # Quick import check for core packages
    $checkCmd = "import fastapi, uvicorn, pymongo, faiss, sentence_transformers, google.generativeai, dotenv, pydantic, pandas, numpy, sklearn, jose, google.auth, passlib, requests"
    & $VenvPython -c $checkCmd 2>$null
    $depsOk = ($LASTEXITCODE -eq 0)

    if ($depsOk -and -not $Force) {
        Add-Result "Backend Packages" "OK" "All core Python packages are installed"
    } elseif ($SkipInstall) {
        Add-Result "Backend Packages" "FAIL" "Missing Python packages in backend\venv. Run .\setup.ps1"
    } else {
        Write-Host "  Installing Python packages from backend\requirements.txt (this may take several minutes on first run)..." -ForegroundColor Yellow
        & $VenvPython -m pip install --upgrade pip
        & $VenvPip install -r $reqPath
        if ($LASTEXITCODE -eq 0) {
            Add-Result "Backend Packages" "OK" "Installed backend\requirements.txt"
        } else {
            Add-Result "Backend Packages" "FAIL" "pip install failed. Check internet connection and error output above"
        }
    }
}

# ---------------------------------------------------------
# 7. Install Frontend npm Dependencies
# ---------------------------------------------------------
Write-Host "[7/8] Checking frontend npm packages..." -ForegroundColor Cyan
$nodeModulesPath = Join-Path $FrontendDir "node_modules"
$nextBinPath     = Join-Path $nodeModulesPath ".bin\next.cmd"

if ((Test-Path $nextBinPath) -and -not $Force) {
    Add-Result "Frontend Packages" "OK" "node_modules already installed"
} elseif ($SkipInstall) {
    Add-Result "Frontend Packages" "FAIL" "frontend\node_modules missing. Run .\setup.ps1"
} elseif (-not $nodeInfo -or -not $nodeInfo.Valid) {
    Add-Result "Frontend Packages" "FAIL" "Cannot run npm install because Node.js >= 20.9.0 was not found"
} else {
    Push-Location $FrontendDir
    try {
        $npmCmd = Join-Path (Split-Path -Parent $nodeInfo.Path) "npm.cmd"
        if (-not (Test-Path $npmCmd)) { $npmCmd = "npm" }
        Write-Host "  Running npm install in frontend\..." -ForegroundColor Yellow
        & $npmCmd install
        if ($LASTEXITCODE -eq 0) {
            Add-Result "Frontend Packages" "OK" "Installed frontend dependencies"
        } else {
            Add-Result "Frontend Packages" "FAIL" "npm install failed. Check error output above"
        }
    } finally {
        Pop-Location
    }
}

# ---------------------------------------------------------
# 8. Check Dataset, Images, FAISS Index, and MongoDB Data
# ---------------------------------------------------------
Write-Host "[8/8] Checking data assets & MongoDB collection..." -ForegroundColor Cyan
$csvPath    = Join-Path $ProjectRoot "cleaned_food_recipes.csv"
$imagesDir  = Join-Path $ProjectRoot "Food_Images"
$faissPath  = Join-Path $BackendDir "embeddings\recipe_index.faiss"

if (Test-Path $csvPath) {
    $csvSizeMb = [math]::Round((Get-Item $csvPath).Length / 1MB, 2)
    Add-Result "Dataset CSV" "OK" "cleaned_food_recipes.csv ($csvSizeMb MB)"
} else {
    Add-Result "Dataset CSV" "WARN" "Missing cleaned_food_recipes.csv (needed only if importing fresh MongoDB data)"
}

if (Test-Path $imagesDir) {
    $imgCount = (Get-ChildItem -LiteralPath $imagesDir -File -ErrorAction SilentlyContinue | Measure-Object).Count
    Add-Result "Food Images" "OK" "Food_Images\ ($imgCount files)"
} else {
    Add-Result "Food Images" "WARN" "Missing Food_Images\ folder (recipe images will fall back to placeholder)"
}

if (Test-Path $faissPath) {
    $faissSizeMb = [math]::Round((Get-Item $faissPath).Length / 1MB, 2)
    Add-Result "FAISS Index" "OK" "backend\embeddings\recipe_index.faiss ($faissSizeMb MB)"
} else {
    Add-Result "FAISS Index" "WARN" "Missing recipe_index.faiss (will be auto-built from MongoDB on first backend startup)"
}

if ($venvReady) {
    $env:PYTHONUTF8 = "1"
    $pyMongoCheck = @"
import sys
sys.path.insert(0, r'$BackendDir')
from core.db import db
try:
    db.connect()
    count = db.get_collection('recipes').count_documents({})
    print(f'COUNT={count}')
except Exception as e:
    print(f'ERR={e}')
"@
    $mongoOut = (& $VenvPython -c $pyMongoCheck 2>&1 | Out-String)
    if ($mongoOut -match 'COUNT=(\d+)') {
        $docCount = [int]$Matches[1]
        if ($docCount -gt 0) {
            Add-Result "MongoDB Data" "OK" "$docCount recipes in food_rag_db.recipes"
        } else {
            Add-Result "MongoDB Data" "WARN" "Collection food_rag_db.recipes is EMPTY (0 docs). Import cleaned_food_recipes.csv (see SETUP_GUIDE.md)"
        }
    } else {
        Add-Result "MongoDB Data" "WARN" "Could not verify MongoDB recipes count. Ensure MongoDB is running and MONGO_URI is valid"
    }
}

# ---------------------------------------------------------
# Summary
# ---------------------------------------------------------
Write-Host ""
Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "  Setup Summary" -ForegroundColor Cyan
Write-Host "=====================================================" -ForegroundColor Cyan
$Summary | Format-Table -AutoSize -Wrap

$failCount = @($Summary | Where-Object { $_.Status -eq "FAIL" }).Count
$warnCount = @($Summary | Where-Object { $_.Status -eq "WARN" }).Count

if ($failCount -gt 0) {
    Write-Host "Setup finished with $failCount FAIL item(s) and $warnCount WARN item(s)." -ForegroundColor Red
    Write-Host "Please fix the FAIL items above (you may need to restart your terminal after winget installs) and re-run .\setup.ps1." -ForegroundColor Yellow
    exit 1
} elseif ($warnCount -gt 0) {
    Write-Host "Setup ready with $warnCount warning(s). Review warnings above before running .\start.ps1." -ForegroundColor Yellow
    Write-Host "To start the project, run: .\start.ps1" -ForegroundColor Green
    exit 0
} else {
    Write-Host "All checks passed! Start the project with: .\start.ps1" -ForegroundColor Green
    exit 0
}
