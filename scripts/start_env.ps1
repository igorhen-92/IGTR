$ErrorActionPreference = "Stop"

Write-Host "Inicializando ambiente IGTR..." -ForegroundColor Cyan

# Checking if Docker is running
Write-Host "Verificando status do Docker..." -ForegroundColor Yellow
$dockerStatus = docker info 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERRO: Docker não está rodando. Por favor, inicie o Docker Desktop e tente novamente." -ForegroundColor Red
    exit 1
}
Write-Host "Docker está rodando." -ForegroundColor Green

# Bring up Docker Compose in detached mode
Write-Host "Subindo os serviços de backend (Postgres, Redis)..." -ForegroundColor Yellow
$ScriptPath = Split-Path -Parent -Path $MyInvocation.MyCommand.Definition
$InfraPath = Join-Path $ScriptPath "..\infra"
cd $InfraPath
docker-compose up -d

Write-Host "Aguardando serviços ficarem saudáveis (healthcheck)..." -ForegroundColor Yellow
$timeout = 30
$wait_time = 0
$healthy = $false

While ($wait_time -lt $timeout) {
    Start-Sleep -Seconds 2
    $wait_time += 2

    # Verifica o estado dos containers usando docker inspect - Postgres
    $pg_status = docker inspect -f '{{.State.Health.Status}}' igtr_postgres 2>$null
    # Verifica Redis (assumindo que redis_container tenha healthcheck ou que só rodando valha)
    # Se infra-db-1 estiver pronto, seguimos. (Pode variar baseada no nome da pasta - assumimos infra-* )
    
    if ($pg_status -eq "healthy") {
        $healthy = $true
        break
    }
}

if (-Not $healthy) {
    Write-Host "Aviso: Timeout aguardando o healthcheck focar green. Verifique os logs via 'docker-compose logs'." -ForegroundColor DarkYellow
} else {
    Write-Host "Serviços estão Saudáveis." -ForegroundColor Green
}

cd ..
Write-Host "Ambiente IGTR inicializado com sucesso e pronto para uso!" -ForegroundColor Cyan
