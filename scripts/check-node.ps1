$ErrorActionPreference = "Stop"

function Test-Command($Name) {
  $null -ne (Get-Command $Name -ErrorAction SilentlyContinue)
}

if (-not (Test-Command "node")) {
  Write-Host "Node.js is not installed or is not in PATH." -ForegroundColor Yellow
  Write-Host "Install Node.js 22 LTS or newer from https://nodejs.org/"
  exit 1
}

if (-not (Test-Command "npm")) {
  Write-Host "npm is not installed or is not in PATH." -ForegroundColor Yellow
  Write-Host "Install Node.js 22 LTS or newer; npm is included."
  exit 1
}

$nodeVersion = node --version
$npmVersion = npm --version

Write-Host "Node: $nodeVersion"
Write-Host "npm:  $npmVersion"

$major = [int]($nodeVersion.TrimStart("v").Split(".")[0])
if ($major -lt 22) {
  Write-Host "Node.js 22 or newer is required." -ForegroundColor Yellow
  exit 1
}

Write-Host "Node environment is ready." -ForegroundColor Green
