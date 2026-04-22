# SETUP DOCUMENTATION CONTRACT V1

> [!IMPORTANT]
> A inobservância deste contrato bloqueia sistematicamente a promoção do Setup para o Cockpit ou para a camada D+1 Realidade. Não há exceções.

## 1. Topologia da Identidade
Todo Setup instanciado no `SovereignEngine` deve materializar seu contrato através de um JSON/Markdown roteável pelo endpoint `/api/v4/setup/{setup_id}/doc` contendo impreterivelmente:
- **`setup_id` / `setup_code`**: Identificador estrito da matriz.
- **`product_id`**: Vinculação obrigatória ao Registry de Produtos (Ex: IGTR_SWING_CORE).
- **`owner`**: Responsável pelo release (Diretoria Quant).

## 2. Ordem de Execução e Bibliotecas Primitivas
A seção tática deve mapear a dependência exata da *Trading Science Library* (TSL):
- `libraries`: Lista de bibliotecas injetadas (ex: `ContextoPro`, `EntradaPro`, `ExitManagerPro`).
- `execution_order`: A cascata lógica de injeção no backtest.
- `versions_frozen`: Hash da versão da Lib utilizada para gerar as 120 métricas (Evita Drift Silencioso).

## 3. Matriz de Parâmetros e Thresholds
- `input_parameters`: Dicionário chave-valor (ex: `{"rsi_period": 14, "vol_threshold": 1.5}`).
- `logic_hash`: Assinatura matemática dos parâmetros garantindo que o Backtest D-730 = Produção.

## 4. O Sistema de 120 Métricas (Contract Outputs)
As 120 métricas produzidas pelo Tracker (Fase 4 da Evolução) devem ser mapeadas em 6 Grupos Navegáveis:
1. **Desempenho (Performance & Edge)**: Winrate, PnL, Drawdown abs/%, Fator de Lucro, Expectância.
2. **Contexto (Context & Regime)**: Winrate no modelo Bear, Winrate no Bull, Filtro de Lateralidade.
3. **Execução (Execution & Slippage)**: Slippage médio em BPS, Frequência de Sinais, Tempo Máximo/Médio Retenção (Bars/Min).
4. **Liquidez (Liquidity & Capacity)**: Volume exigido no Gate, Impacto (Market Impact estimado).
5. **Overfitting (Robustness Lab)**: Teste Monte Carlo, P-Value do Edge, In-Sample vs Out-Of-Sample delta.
6. **DNA/IA (Governance)**: Hypotheses prévias, Veridito da Auditoria LLM, Token costs.

## 5. Fragilidades e D+1 Feedback
Obrigatoriamente a doc exibirá a integração com o Schema Ops:
- Correlações de Risco.
- Casos de "Missed Trades" em Produção e Tracking de Slippage D+1 inserido como gap no Evolution Prompt.

---
**STATUS: RATIFICADO POR DIRETORIA**
**DATA:** 2026-04-22
