@echo off
title IGTR HPC Worker - Nó Local de Processamento
echo ======================================================================
echo            IGTR INSTITUTIONAL - MOTOR DE EVOLUCAO HPC
echo ======================================================================
echo Este terminal e o seu "Cao de Guarda" (Worker Local).
echo Ele esta conectado de forma segura ao banco de dados na Nuvem.
echo.
echo [!] RECOMENDACAO: Mantenha esta janela minimizada durante o dia.
echo Toda vez que voce pedir uma evolucao pelo site, o processamento 
echo pesado usando sua maquina acontecera automaticamente por aqui.
echo.
echo Pressione Ctrl+C a qualquer momento para encerrar o servico.
echo ======================================================================
echo.

python src\scripts\run_v2_hpc_evolution.py
pause
