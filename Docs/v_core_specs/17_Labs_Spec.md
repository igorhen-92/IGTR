# ESPECIFICAÇÃO DE LABORATÓRIOS QUÂNTICOS (V2)

A Arquitetura O.O.S divide a verificação de saúde paramétrica em quatro Laboratórios Estritos de Validação (`RobustezPro`, `OverfitPro`, `AblationPro` e `AtribuicaoPro`).

## 1. RobustezPro
**Foco:** Teste de Stress Físico na Carteira.
**Engenharia:** Monte Carlo Survivability em N trials de sequenciamento temporal + Walk Forwards em Multi-Regimes (Suporta o DSR e Risk of Ruin Score).

## 2. OverfitPro
**Foco:** Detecção Criminal de Data Mining.
**Métricas:**
* **Probability of Backtest Overfit (PBO):** Degradação Logit da Curva IN vs Curva OOS.
* **Edge Concentration:** Verificação vetorial se 80% do lucro veio de 2 trades aleatórios.

## 3. AblationPro
**Foco:** Dano Incremental por Ablação.
**Mecânica:** O Lab rodará o setup removendo explicitamente variáveis (Desliga o filtro RSI ou desliga o MacroContextoPro). O score `dano_incremental` define se aquela variável era lixo ou de fato salvava a tese.

## 4. AtribuicaoPro
**Foco:** DNA do Alfa.
O Setup deu lucro, de onde ele veio? A lib extrai a atribuição cruzada das 13 fases (A Qualidade deflagrou o alvo grande, ou o SaidasPro cortou as perdas rápido de um ativo péssimo?).
