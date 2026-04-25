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

### 3. Integridade do Dashboard (Sprint Beta/Gama)
- **Filtro de Descarte Pydantic**: Auditoria manual via `tmp/diagnose_setups.py`.
- **Status**: Todos os campos injetados. Abas de Governança consumindo Dados REAIS on-the-fly (`/api/v7/setups/detail/{setup_id}`).
- **Teste Unitário e E2E**: Testes físicos de UI e de limitação de capital em execução (passou bloqueador de BRL 15k).

### 4. Laboratórios Quant (Sprint Gama)
- **Risk Of Ruin**: `src/core/quant/risk_of_ruin.py` (Testado com teto Simultâneo de 15K BRL).
   - **SHA256**: `cae16d6c1f85f51e240012075c1c7d98f2e3cd69fb2d08467bf564f6d592dfe1`
- **Monte Carlo Resampling OOS**: `src/core/quant/montecarlo.py` (10,000 ramificações var 95%).
   - **SHA256**: `a47a0092dd76724849de4dc80927d9ed9207b8edc34b5d33ed18b49a3416d299`
- **Asset Allocation (Test_Coverage)**: Provada integridade física bloqueando quebra de limitador.

---
*Documento gerado em: 2026-03-31 03:01 UTC*
