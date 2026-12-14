$ErrorActionPreference = "Stop"

Set-Location (Split-Path -Parent $PSScriptRoot)

if (-not (Test-Path ".venv\Scripts\python.exe")) {
    python -m venv .venv
}

if (-not (Test-Path ".env")) {
    Write-Warning ".env not found; copy .env.example to .env and set GROQ_API_KEY before extracting documents."
}

& ".venv\Scripts\python.exe" app.py