param([ValidateRange(1024, 65535)][int]$Port = 8001)

$ErrorActionPreference = 'Stop'
$cleanSightPython = 'D:\SAIDOCK\envs\eiba\python.exe'
if (-not (Test-Path -LiteralPath $cleanSightPython)) {
    throw 'Activate a Python environment with requirements.txt installed, then run python -m uvicorn api.main:app --host 127.0.0.1 --port 8001 from this checkout.'
}
Push-Location -LiteralPath $PSScriptRoot
try {
    Write-Host "CleanSight development checkout: $PSScriptRoot"
    Write-Host "Open http://127.0.0.1:$Port/ in your browser. Press Ctrl+C to stop."
    & $cleanSightPython -m uvicorn api.main:app --host 127.0.0.1 --port $Port
} finally {
    Pop-Location
}
