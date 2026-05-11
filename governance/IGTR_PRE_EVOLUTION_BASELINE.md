# BASELINE PRÉ-EVOLUÇÃO (IGTR SETUP EVOLUTION PIPELINE)
**Data/Hora Execução:** 11 de Maio de 2026
**Autor:** Antigravity (Sovereign Engine QA)

---

## 1. Status Oficial Corrigido
*   **Status do Ambiente:** **PRODUÇÃO CONTROLADA ESTÁVEL**
*   **Status de Segurança:** Com restrição de segurança conhecida (Render API Key).
*   **Restrição Evolutiva:** PROIBIDO avançar para "Production-Ready Pleno" sem a rotação da chave seguida de E2E Smoke Test.
*   **Purga de Legado:** Conforme auditoria documental restrita, o IGTR foi 100% blindado contra terminologias arcaicas. Toda referência em relatórios ao antigo "GPTrader" foi sumariamente extinta e substituída por "IGTR Setup Evolution Pipeline".

## 2. Evidências de Produção Controlada (Monitoramento D+1)
Extrato diário oficial capturado da Nuvem (Render Datacenter):
*   **Cron Diário (`crn-d7ior...`):** `SUCCEEDED` (Finalizado 2026-05-11T04:49:49Z).
*   **Última Barra Persistida:** `2026-05-08T16:00:00-03:00`
*   **Business Days Gap:** `1`
*   **Market Data Health:** `HEALTHY`
*   **AI Hard Gate:** O cron validou a chave OpenAI provisionada fisicamente no Render e gerou o log de AI Review. Sem a chave, o fluxo trava no Bloco 0.
*   **Ingest / Pipeline Run:** Executado e retido no Postgres Soberano.

## 3. Checklist de Pré-Evolução de Setups (Fase 3 e 4)
Para a engrenagem do *IGTR Setup Evolution Pipeline* girar massivamente (Wave 1), a arquitetura exige o preenchimento formal (Soberano) dos seguintes artefatos e *gates*. Nenhuma evolução de IA passará sem:

| ITEM SOBERANO | STATUS NA BASELINE | AÇÃO BLOQUEANTE PARA EVOLUÇÃO |
|---|---|---|
| **Market Data D+1** | Ativo (Gap: 1 bd) | Falha no endpoint de Health (Status: STALE). |
| **Trade List Real** | Baseada em Postgres | IA proibida de iterar sobre Mocks ou JSONs cegos. |
| **Product Ativo** | Declarado no Flow | Flow não avança se o produto do mercado não constar no cofre. |
| **Setup Type / Instance / Version**| Versionamento Ativo | Evolução exige a rastreabilidade do Setup Lineage pai/filho. |
| **Setup Policy (Regimes)** | Configurado | Faltas nas delimitações de Regime da B3 causam AI Incident. |
| **120 Métricas Institucionais**| Suportadas no Source of Truth | Sem a matriz completa de cálculo (Ex: Calmar, VaR), a IA rejeita. |
| **AI Audit (Promotion Gate)** | Hard Gate Injetado | O pipeline diário cai com `Exit 1` se o Veridito IA estiver ausente. |
| **Rollback / Freeze** | Suportado | Setups rebaixados de Sharp Ratio travam automaticamente em Freeze. |

## 4. Gaps Remanescentes (Antes da Wave 1)
- O `Fragility Register` da Render API Key foi mantido ativo.
- A base de testes automatizada local possui 105 execuções. Elas precisam ser pareadas com o Render para que atestem validade sobre a nuvem e não somente sobre o Mock local (Teste Híbrido).

## 5. Plano de Execução da Primeira Wave (IGTR Setup Evolution Pipeline)
Uma vez assinado este Baseline, a Primeira Onda (Wave 1) atuará conforme as restrições:
1. **Ativação da Mutação:** O Agente de IA começará a sugerir quebras de parâmetros (`SL/TP`, Multiplicadores, Regimes).
2. **Backtesting Vetorial Limitado:** Validação estrita das 120 métricas contra as barras D+1 armazenadas no PostgreSQL.
3. **Audit Board:** Toda promoção de variante (Filho > Pai) será redigida via Markdown no Evidence Registry para aprovação manual do Owner antes da injeção física.
4. **Isolamento Absoluto:** *Confirmo documentalmente a ausência formal de lógicas "Climb" ou "GPTrader" na camada operacional validada. O IGTR correrá em pista limpa, 100% autossuficiente.*
