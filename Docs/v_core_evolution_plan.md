# V-Core Evolution Plan (IGTR vs PineScript)

Este documento atesta a superioridade arquitetural irrefutável do **V-Core (Python)** sobre o legado em PineScript, garantindo aderência matemática ao Master Blueprint Universal e eliminando todas as dependências de orquestração local (front-end).

## 1. O Vício do PineScript (Legacy)
O modelo PineScript antigo operava sob um paradigma *Monolítico Reativo*:
- **Alocação Cega**: Toda vez que o PineScript dava "Buy", ele consumia % fixo do caixa ou contratos fixos (Mock sizing), sem capacidade de coordenar com outros ativos.
- **Microestrutura Inexistente**: Gatilhos baseados em `close > high[1]` desconsideravam a velocidade da absorção (Order Flow).
- **Semântica Pobre**: Trades falhos se reduziam a um `strategy.exit` frio, não gerando base comportamental.

## 2. A Reconstrução V-Core (Contrato das 11 Bibliotecas)

O V-Core quebra o trade em **11 Bibliotecas Modulares e Auditoráveis**. A partir desta aprovação operacional, Python assume a orquestração institucional:

### 2.1. O Ciclo de Entrada e Decisão
- **`SinaisPro`**: Fim do "close cruzou média". O sinal passa a ser taxado com `qualidadeEstrutural` e `clarezaDoGatilho`. No nível L4, teremos validação microestrutural baseada em Volume Profile, identificando expansões fluidas.
- **`MacroContextoPro` e `ContextoGrupoPro`**: Lêem estado Macro (SHOCK/STABLE) e Força Relativa Setorial (LEADER/LAGGER) **antes** de enviar dados para a máquina local.
- **`ContextoPro`**: Cruza o Macro e Local em um Regime Ouro (Regime Intelligence Layer).
- **`QualidadePro` e `AvaliacaoPro`**: O trade recebe seu **Conviction Score**. PineScript dependia do analista. O V-Core gera pontuações matemáticas de *Estabilidade Paramétrica*. Margens de Spread ou *Whipsaws* destróem o score na origem.

### 2.2. A Matemática do Investimento (Risco e Parâmetros)
- **`PoliticaRiscoPro` (ATR Dynamic Weighting)**: Acaba o "risco 1%". Uma ação de baixa volatilidade recebe lote massivo, e ativos histéricos (Tail Risk) têm seu risco asfixiado matematicamente (`adjustedRisk = baseBudget * (ATR_Baseline / ATR_Current)`).
- **`PoliticaParametrosPro`**: O Stop Loss passa a considerar o Spread Vivo e a Microestrutura, afastando "stops finos" se a liquidez estiver baixa (`beBufferEfetivo`).

### 2.3. Gestão e Memória Viva
- **`ExecucaoPro` e `SaidasPro` (Edge Decay)**: Diferente do PineScript (espera bater no Stop/Target), o V-Core avalia a barra viva. Se o MacroContexto se inverter ("Deterioração de Contexto"), ocorre o liquidação controlada da operação.
- **`RegistrosPro`**: Gera o `Narrativa de Decisão`, escrevendo ativamente a história no banco para uso da máquina lógica Gemini D+1.

### 3. A Governança do Motor (Portfolio Construction)
As 11 bibliotecas não fecham lote. Elas entregam a convicção para o novíssimo **`portfolio_construction.py`**.  
Ele gerencia a Carteira Global (ex: Produto B3 Swing 15K). Uma vez empilhados os scores, aloca R$ 8k para os de elite, R$ 5k para intermediários, mantendo R$ 2k em caixa para aguentar drawdowns. Setups com pontuação sub-crítica não operam. 

**Veredicto**: V-Core supera massivamente PineScript pelo uso do **Contexto Sistêmico Assegurado**, onde o trade não é um sinal gráfico de TV, mas sim uma hipótese estatística coordenada.
