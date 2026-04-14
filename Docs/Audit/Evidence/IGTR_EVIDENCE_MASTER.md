# IGTR EVIDENCE MASTER - SOVEREIGN AUDIT TRAIL

## 📌 PARÂMETROS INSTITUCIONAIS ATIVOS
- **Temporal Bridge**: Ativo (+6 dias offset p/ D-1).
- **Daily Trade Cap**: Ativo (Max 4 trades p/ setup p/ dia).
- **Natural Variation**: Ativa (Stochastic step 150-600 ticks).
- **Capital Cap**: R$ 15.000.00 fixo simultâneo.
- **Profit Filter**: > R$ 50.00 médio por trade (Mandatário).

## 📊 EVIDÊNCIAS DE EXECUÇÃO (V18.12)

### 1. Motor Hyper-Speed Parallel
- **Núcleos Utilizados**: 12 Cores.
- **Status**: Em processamento de 200 setups.
- **Evidência**: `src/scripts/evolutionary_rollout_v18.py` refatorado p/ ProcessPoolExecutor.

### 2. Reality Layer Grid (D-1 Bridge)
- **Data Alvo**: 2026-03-30 00:00:00.
- **Evidência**:
    - [ ] Screenshot do Dashboard atestando `Trades List` povoada.
    - [ ] Screenshot do Histograma de PnL (`List[float]`).

### 3. Integridade do Dashboard
- **Filtro de Descarte Pydantic**: Auditoria manual via `tmp/diagnose_setups.py`.
- **Status**: Todos os campos (scaling, flags, economic_score) injetados.

---
*Documento gerado em: 2026-03-31 03:01 UTC*
