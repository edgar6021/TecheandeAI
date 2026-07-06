$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".env")) {
  Copy-Item ".env.example" ".env"
  Write-Host "Created .env from .env.example"
}

try {
  docker info *> $null
} catch {
  Write-Host "Docker Desktop is not running or Docker is not available." -ForegroundColor Yellow
  Write-Host "Start Docker Desktop, then run: docker compose up --build"
  exit 1
}

docker compose up --build
