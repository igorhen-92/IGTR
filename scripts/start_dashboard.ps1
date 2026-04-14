# IGTR Institutional Dashboard: Sovereign Startup Script (REC3-ELITE)
# Permanent Solution for "Address already in use" and "Blank Dashboard"

$ErrorActionPreference = "Stop"

Write-Host "🚧 [STAGE 1] Hard Reset port 8000..."
$conns = Get-NetTCPConnection -LocalPort 8000 -ErrorAction SilentlyContinue
if ($conns) {
    $pids = $conns | Select-Object -ExpandProperty OwningProcess -Unique
    foreach ($p in $pids) {
        Stop-Process -Id $p -Force -ErrorAction SilentlyContinue
    }
    Start-Sleep -Seconds 2
}

Write-Host "🚀 [STAGE 2] Starting V14.8-ELITE..."
$env:PYTHONPATH = "."
$env:IGTR_ENV = "HML"

# Use Start-Process to avoid hanging the terminal
Start-Process python -ArgumentList "src/dashboard/app.py" -NoNewWindow

Write-Host "⏳ [STAGE 3] 10s Warm-up..."
Start-Sleep -Seconds 10

try {
    $res = Invoke-RestMethod -Uri "http://127.0.0.1:8000/api/health" -Method Get -TimeoutSec 5
    Write-Host "✅ [SUCCESS] Dashboard SOBERANO ativo!"
    Write-Host "📊 Setups: $($res.count)"
} catch {
    Write-Host "⚠️ [WARN] Dashboard logado mas health check falhou. Verifique manualmente."
}
