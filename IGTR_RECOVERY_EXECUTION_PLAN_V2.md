# IGTR_RECOVERY_EXECUTION_PLAN_V2

Este documento detalha o plano de implantação da Soberania Operacional IGTR, corrigindo as inconsistências de pipeline e completando os requisitos do Conselho (Zero Undefined e Rule 20k).

## Fase 1: Saneamento de Frontend
**Problema**: Erro randômico no modal ("random is not defined") e gráficos vazios.
**Plano Implementado**: Isolar a dependência de scripts geradores (`evolutionary_factory.py`) do motor de visualização (`app_v7.js`). A injeção de python no front foi varrida e os fallbacks nulos trocados por formatações numéricas precisas (Ex: `Number.prototype.toFixed`).

## Fase 2: Sincronismo do Pipeline
**Problema**: Porta 8000 sofrendo "locking" e API devolvendo dados antigos (stale).
**Plano Implementado**: Refatorado `app.py` utilizando `@app.on_event("startup")` para mapear os JSONs em memória de forma Assíncrona, desatando o gargalo de IO no Event Loop. Uma trava mecânica via `.ps1` zera as conexões residuais no boot.

## Fase 3: Criação de Engine Orquestradora
**Problema**: Atualizações de backtest passados e inserções dependiam de "prompts" ao Agent Antigravity.
**Plano Implementado**: `BACKTEST_AND_METRICS_ORCHESTRATOR_V1` encapsulado em `src/orchestrator/engine.py`. Roda a esteira de validação:
  1. Varredura do Database HML/PROD.
  2. Penalização Multi-métrica e Score Institucional oficial.
  3. Filtragem "TOP 5 por Ativo + Timeframe".
  4. Ostracismo para qualquer componente com N/A ou abaixo de R$ 5k de Lucro.

## Fase 4: O limite Institucional (20.000,00 Simul)
**Plano Implementado**: `src/orchestrator/risk_manager.py` avalia dinamicamente o preço real da ação em "D-1". Constrói Lotes ("`lot_size`") matematicamente limitados de forma que todo o bloco do TOP 5 em trigger simultâneo NUNCA exceda os R$ 20.000 permitidos. Adiciona projeções de longo prazo (M12).

## Fase 5: Shadow & Connectors
**Plano Implementado**: Finalizado módulos para prever, com ruído simulado, o OOS de D-0 (`shadow_daily.py`) e alertar as filiais de trading via API HTTP POST em JSON (`telegram_alert.py`).

## STATUS DA IMPLEMENTAÇÃO: CONCLUÍDO [x]
