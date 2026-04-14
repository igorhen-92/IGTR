# IGTR RECOVERY EXECUTION PLAN V1
*Plano de Ação de 48h — Priorização e Saneamento Crítico*

Este plano define as ações concretas para sanar os gaps detectados na auditoria REC3. Nenhum item pode ser omitido.

---

## 🚀 FASE 1: PRIORIDADE P0 (BLOQUEIOS CRÍTICOS)

### [P0-DASH-01] Saneamento do Middleware de Dados (app.py)
- **ID Master Task**: REC3-DASH-001 / REC3-SYNC-001
- **Causa Raiz**: Redundância de APIs e hardcode de Sync Status.
- **Ação Concreta**:
    1. Unificar endpoints de `/api/v4` a `/api/v9` em um único contrato `/api/v14/setups`.
    2. Integrar `TickIngestionManager` no `/api/health` para validar real-time pulse.
    3. Remover `MOCK_SETUPS` e garantir que o carregamento falhe caso o schema Pydantic seja violado (Fail-Closed).
- **Evidência Exigida**: API Health retornando `STALE_D-1` se o mercado estiver aberto e não houver dados novos.
- **Critério de Aceite**: Dashboard verde neon com latência real.

### [P0-FACT-01] Automação 8 Ondas x 25 Setups
- **ID Master Task**: REC3-FACT-001
- **Causa Raiz**: Execução fragmentada e manual.
- **Ação Concreta**:
    1. Modificar `evolutionary_factory.py` para receber flag `--full` (8 ondas x 25).
    2. Implementar descarte real por correlação K-Means (> 75% clone drop).
    3. Documentar log de "Mutações Descartadas".
- **Evidência Exigida**: `setups_prod.json` com 200 setups válidos.
- **Critério de Aceite**: Geração completa de 200 setups em uma única bateria.

---

## 🛠️ FASE 2: PRIORIDADE P1 (RECONCILIAÇÃO E RANKING)

### [P1-RANK-01] Calibragem do Ranking Decisório
- **ID Master Task**: REC3-AUDT-001
- **Causa Raiz**: Falta de transparência na decomposição de custos XP/B3 no front.
- **Ação Concreta**:
    1. Ajustar `app_v7.js` (renderRanking) para exibir colunas de PnL Bruto e Custo Total.
    2. Adicionar tooltip explicativo sobre o modelo de corretagem RLP.
- **Evidência Exigida**: Screenshot do ranking com custos detalhados.
- **Critério de Aceite**: Soma de setups batendo com o PnL individual detalhado.

---

## 📊 FASE 3: PARECER CONSOLIDADO DAS DIRETORIAS (GATE FINAL)

| DIRETORIA | STATUS | RESPONSÁVEL | OBSERVAÇÃO |
| :--- | :--- | :--- | :--- |
| Arquitetura | [ ] | Arq Lead | Validação de endpoints unificados |
| Dados | [ ] | Data Lead | Validação de Sync Real |
| Quant | [ ] | Quant Lead | Validação de Modelos XP/B3 |
| SRE | [ ] | SRE Lead | Validação de Backup/Restore |
| Governança | [ ] | Gov Lead | Validação de Imutabilidade da Task |

---

**BLOQUEIOS ASSOCIADOS**:
- Bloqueia HML: [P0-DASH-01]
- Bloqueia PROD: [P0-DASH-01, P0-FACT-01]
- Bloqueia Próxima Subonda: [P0-FACT-01]
