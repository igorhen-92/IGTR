# Matriz de Pendências Herdadas: Wave 3.5

Esta matriz documenta formalmente as ressalvas e pendências identificadas durante a Wave 3.5 que devem ser mitigadas e encerradas durante a Wave 4.0 para a declaração de conformidade institucional 100%.

| ID | Ressalva | Origem | Severidade | Dono | Critério de Fechamento | Evidência Exigida | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **R3.5-01** | **Persistência Determinística** | Bloco 2 | Alta | Engenharia | Garantir que signals_v3_5 em `igtr_sovereign.db` nunca contenha dados sintéticos. | Log de Ingestão B3 + Checksum DB. | 🟢 Mitigado |
| **R3.5-02** | **Sincronia Dashboard/Motor** | Bloco 20 | Média | Produto | Eliminar qualquer divergência de ranking entre o JSON do Dashboard e a query SQL. | Relatório de Reconciliação (Match Rate = 100%). | 🟢 Mitigado |
| **R3.5-03** | **Evidência Física Unificada** | Administrativo | Baixa | Governança | Centralizar todos os logs de decisão em um único repositório auditável. | WAVE_3_5_UNIFIED_EVIDENCE_MASTER.json funcional. | 🟢 Concluído |
| **R3.5-04** | **Controle Explícito de Setups** | Bloco 19 | Crítica | Arquitetura | Impedir que setups marcados como "OFF" gerem sinais ou relatórios. | Setup Control Plane ativado e testado. | 🔴 PENDENTE |
| **R3.5-05** | **Auto-Healing de Market Data** | Bloco 23 | Alta | Dados | O sistema deve se auto-atualizar e reprocessar sem qualquer bypass manual. | Log de Auto-Update verificado em cenário Stale. | 🟡 EM EXECUÇÃO |

---

## Aprovação de Encerramento (Wave 3.5)

A Wave 3.5 será considerada **INTEGRALMENTE ENCERRADA** somente após o status de **R3.5-04** e **R3.5-05** atingirem 🟢 Concluído.

**Data da Revisão:** 2026-04-07
**Responsável:** IGTR Autonomous Engine (REC3-V11)
