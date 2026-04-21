# SPEC 5: LIVE FEEDBACK LOOP (D+1) & MICROSTRUCTURE TRACKER

## Missão Central
Emular a capacidade institucional dos maiores fundos Quant ("Feedback Awareness"). Substituir o cego "ganhou/perdeu" pós-trade por uma telemetria forense D+1 que reavalia a intenção matemática originária da Inteligência Artificial versus o atrito bruto da microestrutura de mercado real.

## 1. O Tracking Diário Pós-Sinal (D+1 Telemetry)
Nenhum trade é puramente estático. A partir do envio da Ordem para os canais institucionais (Make.com, OMS), o **Data Ingestion Module** registra o snapshot quântico do ativo:
- `decision_id`, `setup_id`, `state_vector` (Array numpy do estado macro/grupo no segundo x).
- `expected_slippage`, `predicted_hold_time`.

No encerramento financeiro (ou diário para posições Swing vivas), o motor forense reconstrói e deduz:
- **Optimal Exit Variance (OEV)**: O Delta do máximo lucro disponível intradiário frente a devolução estrutural.
- **Microstructure Slippage Leak**: Preço Cotado vs Preço Executado, modelando a fragilidade real do Book.

## 2. Taxonomia Avançada de Fragilidade Estatística
O Pipeline repassa ao LLM Evolution Worker (Fase 1) os diagnósticos:
- `EXECUTION_BLEED`: Atraso ou spread destrutivo superando o Expectancy base (Trade vencedor que perde liquidez).
- `CONTEXT_DRIFT_SEVERE`: Mudança violenta de Regime entre T0 e T1 não penalizada no QualidadePro original.
- `STOP_HUNT_VICTIM`: Estouro de stop cirúrgico na cauda do wick seguido de reversão direcional correta (Falha de Trailing MFE e volatilidade local).
- `EARLY_MFE_COLLAPSE`: Desabamento no Terço Inicial do trade operado, caracterizando armadilha de liquidez do Smart Money.

## 3. Mitigação (Anti-Degradation)
Atuações retroativas automáticas:
- Ajuste emergencial do `MarketConstraintPack` para dobrar a tolerância exigida e reduzir o Rating do Setup.
- Feedback de *Overfit Correction* enviado p/ Base de Modelos: Setups "viciados" no mesmo desvio penalizam coletivamente a matriz originária.
