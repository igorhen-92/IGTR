# EVOLUTION READINESS CARD: PHASE 3 (CONTROLLED)

**Status:** PRONTO PARA EXECUÇÃO EM AMBIENTE DE LAB (NÃO AUTORIZADO PARA PRODUÇÃO).
**Objetivo:** Este card autoriza exclusivamente um *Smoke Test* do motor evolucionário (IA/Genética) dentro de limites estritos, garantindo que a mutação e a orquestração do banco de dados ocorram sem estourar custos nem afetar produção.

## 1. ESCOPO AUTORIZADO
*   **Ambiente:** LAB / HML (Homologação).
*   **Ativos Permitidos (Max 3):** PETR4, VALE3, ITUB4 (Ativos de alta liquidez e comportamento previsível para validar a State Machine com dados densos).
*   **Variantes (Mutações):** Máximo de 5 por ativo.
*   **Fases:** 1 única rodada (Single Generation).
*   **Promoção:** PROIBIDA.
*   **Shortlist Final:** PROIBIDA.
*   **Produção:** PROIBIDA.

## 2. PRÉ-REQUISITOS
### Atendidos
- [x] Estrutura Vetorizada de Backtest implementada.
- [x] Motor de Penalidades (Qualidade) isolado.
- [x] BRL extirpado do algoritmo base.
- [x] Produto *SWING_TRADE_B3_CURTO_15K* cadastrado na política.
- [x] Testes Anti Look-ahead validados em pipeline isolado.

### Faltantes (Ver Fragility Register)
- [ ] Validação de dados (YFinance/B3) conectada e higienizada.
- [ ] Banco de Dados (Postgres/Supabase) para persistir o *VariantRegistry*.
- [ ] Conexão da IA (LLM Agent) com guardrails de mutação.

## 3. CRITÉRIOS DE SUCESSO DO SMOKE TEST
A execução só será considerada bem sucedida se gerar como output para todas as 15 variantes (3 ativos x 5 mutações):
1.  `TradeList` populada e validada no schema.
2.  `policy_hash` único para cada variante.
3.  ID tracking: `mutation_id`, `variant_id`, `baseline_id`, `run_id`.
4.  `random_seed` registrado para reprodutibilidade.
5.  Métricas: Sharpe, Max Drawdown_R e DSR/Complexity calculados.
6.  `Evidence Bundle` do Run persistido.
7.  **Status Final de todas as variantes deve obrigatoriamente ser:** `REJEITADA`, `OBSERVAÇÃO` ou `CANDIDATA LAB`. O sistema falha criticamente se registrar qualquer variante como `PROD`.

## 4. COMANDOS FUTUROS SUGERIDOS (NÃO EXECUTAR AGORA)
```bash
# Smoke test local (Simulação de IA em 1 geração):
python igtr_core/workers/evolution_worker.py --env LAB --assets PETR4,VALE3,ITUB4 --max-variants 5 --generations 1

# Exportar resultados de backtest do motor para CSV de auditoria
python igtr_core/scripts/export_variant_results.py --run-id <run_id_gerado>
```
*Atenção: A execução destes comandos ainda está bloqueada pelas fragilidades arquiteturais de Cloud apontadas no Fragility Register.*
