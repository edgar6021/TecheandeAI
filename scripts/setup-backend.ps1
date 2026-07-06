$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

$python = "py"
$pythonArgs = @("-3.11")

try {
  & $python @pythonArgs --version | Out-Null
} catch {
  Write-Host "Python 3.11 is required. Install it or adjust this script to Python 3.12." -ForegroundColor Yellow
  exit 1
}

if (-not (Test-Path ".venv")) {
  & $python @pythonArgs -m venv .venv
}

.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt

Write-Host "Backend environment is ready: .venv" -ForegroundColor Green
