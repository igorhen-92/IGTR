# CONTRACT_SETUP_EVOLUTION_4PHASE_V2 (REFINED)

## Missão Central e Filosofia
A evolução institucional **NÃO DEVE** ser um caça-níqueis de parâmetros (curve fitting). O objetivo é gerar lógicas adaptativas baseadas na observação de fragilidades do motor perante ciclos de mercado. O processamento assíncrono profundo (Render/Worker) analisa o Data Stream real e propõe mutações estruturais (Não "mudar um Período de 14 para 15", mas "Adicionar um filtro de coesão de grupo no ContextoGrupoPro antes de engatilhar Reversão à Média").

## Configuração do Motor
- **Escopo Base**: Transações da cesta oficial de 68 Ativos B3.
- **Amplitude Operacional**: 10 Variantes Puramente Semânticas por ativo na rodada e 10 de Crossover.
- **Estrutura do Loop**: 4 Fases incrementais e iterativas.

---

## 4 FASES DE INTELIGÊNCIA ALGORÍTMICA

### Fase 0: Briefing Deep-Estatístico & Assimilação de Feedback D+1
**Objetivo**: Diagnosticar o "Câncer Algorítmico" que gerou o Drawdown atual ou a estagnação do Edge do setup legado.
**Detalhes de Operação**:
- Absorve integralmente os retornos vivos e o Edge Realizado da tabela `dplus1_reviews` via Live Feedback Loop.
- Levanta Baseline, mapeando as 60 Métricas Multidimensionais estabelecidas no *Metric Registry V2*.
- Conduz clusters semânticos: *Por que 80% das falhas OOS (MISSED_BY_GAP ou FAILED_BY_STOP) nesse setup ocorreram sob o regime 'Chop' (Falta de Direção)?*
- Calcula Baseline de **Probability of Backtest Overfit (PBO)** da versão original antes da IA intervir.
**Mitigação de Fragilidade**: Elimina o erro do robô tentar consertar "Trade Ruim" ajustando Take Profit, revelando que a dor provém essencialmente de operar em gap num regime contra-tendência.

### Fase 1: Gênese da Hipótese (Inovação Semântica LLM)
**Objetivo**: Substituir o chute humano enviesado por um motor criativo que propõe defesas lógicas de mercado e não apenas correções lineares.
**Detalhes de Operação**:
- O *Gemini Flash / OpenAI GPT-4* assume a persona de um Quant Architect Focado em Risco e Estabilidade.
- Lê o pacote de debilidades de Fase 0.
- **Saída Rigorosa de JSON**: Proposto modelo `Hypothesis_Semantic_Delta_Pack`.
- **Inovação Constrita**: A IA está *bloqueada* de alterar números estúpidos. Ela deve indicar Modificadores Estaduais, como: `[NOVA REGRA]: Só autorizar Trades se GroupTrend da ContextoGrupoPro tiver pontuação superior a 60 garantindo Rally Setorial Coeso`.
**Mitigação de Fragilidade**: Previne IA de entregar código injetivo destrutivo gerando "Código Seguro" montado contra as interfaces das 23 Bibliotecas V-Core.

### Fase 2: Geração Dinâmica e Sanity Constraints
**Objetivo**: Materializar a Hipótese e multiplicá-la respeitando a Doctrina e Thresholds Governamentais do Projeto.
**Detalhes de Operação**:
- Desdobramento da Regra Matriz da Hipótese em 10 combinações ramificadas aceitáveis que mapeiam a fronteira da modificação proposta.
- O Orchestrator cadastra nativamente o Tracking Id da Geração (`evolution_variants`), travando a linhagem rastreável para auditoria do *AblationPro*.
- **Constraint Check Automático**: Aborta imediatamente sem Backtest caso a variante proponha, por exemplo, operar 350 vezes no mês dentro de um Projeto de Swing Conservador de Baixa Rotação (Proteção contra Insanidade de Frequência).

### Fase 3: Backtest de Alta Fidelidade e Estresse Quantitativo
**Objetivo**: Suar sangue na arena matemática real. Simulando taxas, Gaps, e cenários cruéis.
**Detalhes de Operação**:
- O motor de Backtest é submetido aos candles base reconstruindo Wicks reais para detectar Slipages em MAE agressivos.
- Avalia as mais de 60 Métricas de Qualidade (Registry V2), incluindo DSR (Deflated Sharpe Ratio), Ulcer Index, Gain-to-Pain, e Volatility_of_Equity_Curve.
- **Engenharia do Caos**: Injeção da biblioteca *RobustezPro*. Dispara Amostragem de Monte Carlo transversal à equity curve base gerando Multiversos.
**Mitigação de Fragilidade**: Assegura que o PnL positivo não provém de sorte ou "3 trades milagrosos de ITSA4 na história inteira" usando verificação cega Window OOS e Resampling PBO cruzado.

### Fase 4: Refinamento Rigoroso e Sistema de Eleição de Gate (Shortlist)
**Objetivo**: Blindar a Governança e impedir poluição no ambiente Produtivo e Suborno Estatístico.
**Detalhes de Operação**:
- O *Gemini* retorna avaliando criticamente o próprio monstro que criou versus Baseline original. Ex: "A mutação aumentou Gain/Pain Ratio em 0.60 mas sacrificou 25% de Winrate direcional, justificando a troca com Robustez aprovada em PBO de 5%".
- **Shortlist Automático**: Caso e somente caso atinja o limiar de ferro multi-critério (PBO < 20%, Expectancy Base aceitável e OOS Consistência de Edge), recebe passaporte "LAB-APPROVED".
- Entra no painel V14.7 para decisão humana colegiada (O *Dashboard Contract*). NADA segue adiante sem anuência deliberada da Mesa sobre se ele ascende para estágio SHADOW.

---

## Critérios "Instant-Kill" da IA Limitadora Sumária (Kill Switches)
Nenhuma hipótese avança à frente com as seguintes flags de suicídio, por mais alto que seja o Net Profit:
1. PBO estourado além da margem de aceitação (Indicador de Ilusão).
2. OOS Degradation acima do limit lock. Estratégia "Vira Pó" em contatos com os novos cenários ao final do corte Data-Mining real live.
3. Edge Concentration Gini Extremamente Pobre: Lucro esporádico totalmente refém de poucas tacadas.
4. Capital Immobilization Cost: Trade fica refém e preso empacado meses a fio queimando Custo de Oportunidade.
