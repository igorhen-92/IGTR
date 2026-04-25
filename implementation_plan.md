# FINALIZAÇÃO: HARD GOVERNANCE & EVIDENTIAL PROOF

Este documento detalha o sprint cirúrgico para finalizar estritamente os sub-itens 5 a 12 pendentes no `task_principal.txt`. O foco desta fase é puramente extração de evidências, auditoria e renderização fidedigna.

## User Review Required

> [!WARNING]
> O painel interativo (Frontend via Alpine.js/Tailwind) vai conectar DIRETAMENTE aos campos matemáticos calculados no sprint anterior para exibir as 120 métricas. Nenhuma "Waiting Lab" será exibida, apenas números e avaliações brutas (ex: `margin_efficiency`, `recovery_factor`, `largest_loss`). Validaremos via Dump se os Agentes gravaram seus tokens adequadamente.

## Proposed Changes

### [NEW] Evidência Material & Dumps
#### [NEW] [scripts/export_evidence.py](file:///C:/Projetos/IGTR/scripts/export_evidence.py)
- Script soberano responsável por extrair passivamente do PostgreSQL local toda a base de logs de Inteligência Artificial (`ai.ai_request_logs`) com a contagem estrita de tokens.
- O script vai gerar os relatórios em `C:\Projetos\IGTR\evidence\orchestrator_tokens.json` e `C:\Projetos\IGTR\evidence\robustness_final.json`.

### [MODIFY] Dashboard & 120 Metrics Renderização
#### [MODIFY] [app_v7.html](file:///C:/Projetos/IGTR/src/dashboard/templates/app_v7.html) & [app_v7.js](file:///C:/Projetos/IGTR/src/dashboard/static/js/app_v7.js)
- Integrar **Alpine.js** (`x-data`) para gerenciar as "Abas" das 120 métricas operacionais reais, abolindo qualquer lógica jQuery espúria nestes componentes.
- Utilização de modais em **Tailwind CSS** com `glass-panel` para ler os Dicionários aninhados enviados pelo endpoint (`setup.performance.*`, `setup.context.*`, etc).

### [NEW] Checksum Global
#### [NEW] [scripts/verify_completion.py](file:///C:/Projetos/IGTR/scripts/verify_completion.py)
- Script final varrendo o projeto para computar um Hash criptográfico único atestando que **NÃO EXISTE LACUNA** (sem arquivos órfãos não rastreados, sem mocks detectados por Regex em métricas-chave).

## Verification Plan

### Automated Tests
- Executaremos os scripts de Export gerando os Dumps no disco. Lendo os JSONs exibiremos se o tráfego LLM existiu e possui a métrica `token_cost` válida.
- Verificação do sumário Hash SHA256 emitido no log, declarando o status Master Finalizado.
