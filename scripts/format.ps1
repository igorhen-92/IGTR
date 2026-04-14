$ErrorActionPreference = "Stop"

Write-Host "Iniciando Formatação e Linting do IGTR..." -ForegroundColor Cyan

$ScriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location (Join-Path $ScriptPath "..")

Write-Host "`n[1/2] Rodando Ruff (Fix mode)..." -ForegroundColor Yellow
ruff check --fix .

Write-Host "`n[2/2] Rodando Black (Auto-formatting)..." -ForegroundColor Yellow
black .

Write-Host "`n✔ Código formatado e de acordo com as regras de qualidade!" -ForegroundColor Green
