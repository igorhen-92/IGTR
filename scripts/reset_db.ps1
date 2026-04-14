$ErrorActionPreference = "Stop"

Write-Host "============================" -ForegroundColor Red
Write-Host " RESETANDO BANCO DE DADOS IGTR " -ForegroundColor Yellow
Write-Host "============================" -ForegroundColor Red

$ScriptPath = Split-Path -Parent $MyInvocation.MyCommand.Path
$InfraPath = Join-Path $ScriptPath "..\infra"
cd $InfraPath

Write-Host "`n[1/4] Derrubando containers e zerando volume de dados..." -ForegroundColor Cyan
docker-compose down -v

Write-Host "`n[2/4] Subindo infraestrutura limpa..." -ForegroundColor Cyan
Set-Location ..
.\scripts\start_env.ps1

Write-Host "`n[3/4] Acionando Migrations do Zero absoluto..." -ForegroundColor Cyan
$env:DATABASE_URL="postgresql+psycopg://igtr_user:igtr_password@localhost:5432/igtr_db"
# Fallback to local pip if venv fails inside a simple PS context
if (Test-Path ".\.venv\Scripts\Activate.ps1") {
    . ".\.venv\Scripts\Activate.ps1"
}
alembic upgrade head

Write-Host "`n[4/4] Executando validacao agressiva de banco..." -ForegroundColor Cyan
python scripts\validate_db.py

Write-Host "`n[5/5] Testes de Suite..." -ForegroundColor Cyan
python -m pytest tests/

Write-Host "`n Operacao Concluida com Sucesso Absoluto!" -ForegroundColor Green
