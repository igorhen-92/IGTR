$ErrorActionPreference = "Stop"

Write-Host "Desligando ambiente IGTR..." -ForegroundColor Options

cd infra
docker-compose down

cd ..
Write-Host "Ambiente desligado com segurança." -ForegroundColor Green
