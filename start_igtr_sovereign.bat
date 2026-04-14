@echo off
title IGTR Dashboard - Sovereign Mode
cd /d "%~dp0"
set PYTHONPATH=.
set PYTHONIOENCODING=utf-8
set PYTHONUTF8=1
chcp 65001 > nul

echo.
echo  ============================================================
echo   IGTR Institutional Dashboard   [Sovereign Mode - v1.7]
echo  ============================================================
echo.
echo  [INIT] Verificando dependencias...
.\.venv\Scripts\python.exe -c "import uvicorn, fastapi, h5py; print('  [OK] uvicorn / fastapi / h5py')" 2>&1
if errorlevel 1 (
    echo  [ERRO] Dependencias faltando! Rodando instalacao...
    .\.venv\Scripts\pip.exe install uvicorn fastapi h5py
)

echo.
echo  [BOOT] Iniciando dashboard na porta 8000...
echo  [INFO] Acesse: http://127.0.0.1:8000
echo.
echo  Pressione Ctrl+C para encerrar.
echo  ============================================================
echo.

.\.venv\Scripts\python.exe -m uvicorn src.dashboard.app:app --port 8000 --host 127.0.0.1 --reload

echo.
echo  [INFO] Dashboard encerrado.
pause
