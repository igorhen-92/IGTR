# Catálogo Mestre de Setups: IGTR Wave 4.0 Soberana

Este documento é a Fonte da Verdade institucional para todos os algoritmos ativos.

---

## 📐 Matriz Geral de Governança

| Setup ID | Nome Oficial | Versão | Status | Owner | Data Revisão |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **IBREAK_V12** | Institutional Breakout | V1.2.0 | **ATIVO** | IGTR Quant | 2026-04-07 |
| **NR7_EXP** | Narrow Range 7 (Exponential) | V2.1.0 | **ATIVO** | IGTR Quant | 2026-04-07 |
| **PULLBACK_V8** | Adaptive Pullback Hunter | V8.4.1 | **ATIVO** | IGTR Quant | 2026-04-07 |
| **TRIPLE_SCREEN_V4** | Elder's Triple Screen (Mod) | V4.0.0 | **ATIVO** | IGTR Quant | 2026-04-07 |

---

## 📄 Especificações Detalhadas (Bloco 3)

### 1. IBREAK_V12 (Institutional Breakout)
- **Objetivo**: Capturar rompimentos de volatilidade confirmados por volume institucional.
- **Contexto de Uso**: Ações de alta liquidez (PETR4, VALE3, etc).
- **Lógica de Entrada**: Fechamento acima da banda superior de Keltner com Volume > 1.5x média de 20 períodos.
- **Lógica de Saída**: Trailing stop pela média móvel exponencial de 9 períodos (EMA9).
- **Regra de Stop**: Inicial na média central de Keltner.
- **Regra de Alvo**: 3x o risco inicial.
- **Filtros**: ADX(14) > 25 (Tendência).
- **Regime Esperado**: Alta Volatilidade / Tendência Iniciada.
- **Regimes Proibidos**: Squeeze de Bollinger.
- **Falhas Conhecidas**: Whhipsaws em mercados de baixa.
- **Riscos Conhecidos**: Derrapagem (Slippage) em rompimentos.

### 2. NR7_EXP (Narrow Range 7 - Exponential)
- **Objetivo**: Antecipar expansão de volatilidade após contração extrema.
- **Lógica de Entrada**: Candle com o menor range (H-L) dos últimos 7 dias. Entrada na superação da máxima do candle NR7.
- **Lógica de Saída**: Saída após 2 candles de expansão ou alvo de 5%.
- **Filtros**: Preço acima da SMA200.
- **Regime Esperado**: Início de impulsão após repouso.
- **Riscos**: Falta de follow-through.

### 3. PULLBACK_V8 (Adaptive Pullback)
- **Lógica de Entrada**: Toque na EMA21 durante tendência de alta confirmada por Nuvem de Ichimoku.
- **Stop**: Abaixo do fundo anterior ou mínima do candle de reversão.
- **Alvo**: Projeção de 1.618 de Fibonacci.

### 4. TRIPLE_SCREEN_V4 (Elder Modificado)
- ** fractais**: Filtro Semanal (Impulso) + Filtro Diário (Setup) + Filtro Intradiário (Gatilho).
- **Regime**: Mercados direccionais de longo prazo.

---

## 🛠️ Version Registry & History
- **V11 -> V12 (IBREAK)**: Adição do filtro de volume relativo para evitar picos isolados (Outliers).
- **V3 -> V4 (TRIPLE)**: Integração com o `ExitManagerPro` para saídas dinâmicas.
