# INSTITUTIONAL METRIC REGISTRY V2 (DEEP QUANT AGILE)

O sistema de promoção, controle de *Overfitting* e distribuição do Orçamento de Risco da Diretoria obedece agora a este registro métrico expandido. NENHUM setup avança avaliando isolados como WinRate ou Net Profit. As avaliações exigem cruzamento contextual.

## GRUPO A: PERFORMANCE ABSOLUTA E RETORNO (20 MÉTRICAS)
O impacto financeiro basal e direcional do Setup. Avalia excesso de retorno sobre custos e benchmark.
1. **Net_Profit_BRL**: Lucro Líquido final em Moeda Nacional após todos os custos institucionais simulados.
2. **Net_Profit_Pct**: Retorno percentual ponderado do capital alocado àquele setup.
3. **Gross_Profit**: Volume total das remunerações brutas vencidas.
4. **Gross_Loss**: Volume total do prejuízo bruto acumulado.
5. **Profit_Per_Trade_Med**: Lucro/Prejuízo mediano (Elimina outliers distorcidos).
6. **Profit_Per_Trade_Avg**: Lucro/Prejuízo médio por operação (Edge líquido fundamental).
7. **Best_Trade_BRL / Worst_Trade_BRL**: Assimetria das caudas nos resultados das ordens concluídas.
8. **Avg_Winning_Trade / Avg_Losing_Trade**: O Peso basal do risco vs retorno bruto.
9. **Projected_12M_Profit**: Projeção com modelo de decadência log-linear anual.
10. **CAGR**: Retorno Composto Anual normalizado do Edge OOS.
11. **Accumulated_Equity_Delta**: Delta do patrimônio total considerando juros do capital preservado.
12. **Absolute_Captured_Ticks**: Volume isolado de *Ticks/Pips* capturados independentes do size posicionado.
13. **Long_Side_Profit**: Retorno exclusivo do DNA comprador.
14. **Short_Side_Profit**: Retorno exclusivo do DNA vendedor.
15. **Unleveraged_Return**: Eficiência sobre custódia sem avalancagem de PnL (Risco Nulo).
16. **Leveraged_Return_Ceiling**: Rentabilidade considerando teto do margin limit.
17. **Benchmark_Delta_Alpha**: Variação em % excedendo a Buy-and-Hold no mesmo período do índice de referência local (IBOV).
18. **Monthly_Average_Profit**: A consistência temporal básica em lotes de 30 dias.
19. **Quarterly_Velocity_Return**: O giro trismestral e eficiência passiva.
20. **Outlier_Adjusted_Return**: Retorno descartando o 1% e o 99% das caudas da distribuição normal.

## GRUPO B: QUALIDADE DE RETORNO E ASSIMETRIA DE EDGE (20 MÉTRICAS)
Define se o Edge provém de inteligência, prêmio de risco orgânico, ou aposta aleatória de cauda esticada.
1. **Expectancy_BRL**: O Valor Esperado institucional da mesa por entrada executada.
2. **Expectancy_R_Multiple**: O Valor Esperado em R (unidades de risco basal).
3. **Profit_Factor_Raw**: Ganho Cruzado clássico vs Dor Absorvida.
4. **Adjusted_Profit_Factor**: PF removendo os três trades mais atípicos do backtest para mitigar ilusionismos.
5. **Sharpe_Ratio**: Índice de retorno isolado do prêmio livre de risco por unidade de Volatilidade.
6. **Sortino_Ratio**: Penalização exclusiva na volatilidade de quedas (Bear Moves).
7. **Calmar_Ratio**: Robustez Anual / Escala de Drawdown Máximo.
8. **Treynor_Ratio**: Sensibilidade do setup às betas generalizadas do portfólio.
9. **Information_Ratio**: Avalia se o Alpha obtido superando benchmark justifica a adoção e o risco divergente.
10. **Win_Rate_Pct**: Percentual bruto de trades fechados em terreno positivo.
11. **Gain_to_Pain_Ratio**: A divisão entre Ganhos Absolutos e Perdas Absolutas.
12. **Omega_Ratio**: Ponderação em probabilidade de vitórias e limiares aceitáveis de taxa.
13. **Ulcer_Index**: A dor contínua diária medida pela profundidade x duração no Drawdown.
14. **System_Quality_Number_SQN**: Índice de viabilidade do Holy Grail do setup. SQN > 3.0 é Elite.
15. **Profit_Per_Bar**: Eficiência máxima do setup baseada no tempo cronológico de tela em que o risco fica exposto.
16. **Streak_Metrics_W / Streak_Metrics_L**: Sequências esperadas de quebras consecutivas de confiança.
17. **Payoff_Ratio**: Fator multiplicador de viabilidade sistêmica contra Win Rate.
18. **Edge_Decay_Speed**: A taxa na qual o Edge da janela OOS degrada com o avanço cronológico "Walk Forward".
19. **Asymmetry_Confidence**: O P-Value das variâncias da distribuição log-retorno do Setup.
20. **Tail_Dependence_Factor**: Independência estatística sobre movimentos macro-abruptos.

## GRUPO C: RISCO INTERNO E REBAIXAMENTO (20 MÉTRICAS)
O custo de dor financeira contínua e as punições de sobrevivência no Drawdown.
1. **Maximum_Drawdown_BRL**: O teto de dor absoluta imposta na conta no período.
2. **Maximum_Drawdown_Pct**: Queda Percentual na curva de crescimento.
3. **Average_Drawdown**: Quantidade média de perdas normais do ecossistema do trading.
4. **Drawdown_Duration_Avg**: Tempo mediano de agonia antes do Break Even Histórico.
5. **Drawdown_Duration_Max**: Pior congelamento de liquidez sem recuperação do Equity.
6. **Risk_of_Ruin_Pct**: % Estatística do modelo destruir o capital alocado integralmente (Must be < 0.1%).
7. **Value_at_Risk_VaR95**: Cenário sombrio projetado a 95% de confidência estatística.
8. **Expected_Shortfall_CVaR**: Rebaixamento médio DENTRO da cauda severa do VaR.
9. **Volatility_of_Equity_Curve**: Variação das PnLs cumulativas da trajetória gerencial.
10. **Tail_Loss_Score**: Proporcionalidade de falhas e Stops catastróficos ocorridos.
11. **Monte_Carlo_95_Drawdown**: Testes de Permutação OOS para testar cenários hipotéticos piores dos infernos.
12. **Margin_to_Equity_Peak**: Concentração de garantias puxadas pelo setup nos estresses de exposição.
13. **Intra_Trade_Max_Excursion_Adverse_MAE_Avg**: Dor contábil não materializada durante sobrevidas dentro do trade.
14. **Peak_Exposure_Score**: O máximo da conta institucional apostada simultaneamente pelas ramificações deste Setup.
15. **Exposure_Time_Pct**: % cronológica diária alocando custódia.
16. **Correlation_To_Base_Beta**: Movimento aderente ou isento do desastre sistêmico do IBOV (Hedge Alpha).
17. **Left_Tail_Event_Frequency**: Batidas letais isoladas mensais.
18. **Capital_Immobilization_Cost**: O custo fixo em Juros para reter dinheiro de margem em setups pesados e lerdos.
19. **Overnight_Gap_Risk_Factor**: Proporcional da perda alavancada atribuída a pular dias com posição montada (Swingers Penalty).
20. **Black_Swan_Sensitivity**: Testes de estresse específicos de estroil sintéticos.

## GRUPO D: EFICIÊNCIA DE EXECUÇÃO, SAÍDAS E EVENTOS OPERACIONAIS (20 MÉTRICAS)
Diagnóstico de máquina de estados. Quão perfeitamente o trade executado segue o cenário matemático imaginado e gerencia ruídos.
1. **Entry_Efficiency_MAE**: A pontaria temporal da entrada frente à sangria de Excursão Adversa Pós-Gatilho.
2. **Exit_Efficiency_MFE**: Avaliação contábil se a estratégia deixa muito lucro de "Excursão Positiva e Retorno" na mesa na devolução do ciclo.
3. **Slippage_Degradation_Factor**: Simulação sensível de espalhamento de book prejudicando Break Eves.
4. **Spread_Sensitivity_Score**: Avalia o peso de ser comido ou travado em spreads agressivos.
5. **Liquidity_Impact_Bps**: Dor por falta de contra-lote em setups que demandam alta agilidade na varrição do limite do HFT.
6. **Trailing_Stop_Hit_Rate**: Taxa em que alvos perdem tração mas conseguem engatar o sistema defensivo MFE base sem perda.
7. **Break_Even_Hit_Rate**: Taxa global em que a sobrevivência zerou o risco contábios sem TP atingido e em zero perdas puras.
8. **Full_Take_Profit_Hit_Rate**: Hit Real no TP Fixo Final sem as travas antecipatórias.
9. **Manual_Forced_Exit_Freq**: Frequência de atuações forçadas por Kill Switches (Aumentou volatilidade letal, saiu urgente do setup).
10. **Average_Hold_Time_Winners**: Cronograma padrão para sucesso (Maturity Timing).
11. **Average_Hold_Time_Losers**: Cronograma padrão para dor e aceitação (Bleeding Limit).
12. **Maintenance_Event_Quality**: Medo estatístico das re-arranjações de lote ocorridas nas reentradas do Sizing Pro do Engine.
13. **Stop_Loss_Quality**: O "Stop-Run Avoidance" - Métrica contra batidas infames na sombra de pavios diários.
14. **Optimal_Exit_Variance**: Gap percentual do lucro efetivo executado frente do máximo disponível do range diário antes de retrações.
15. **Time_To_First_Target**: Quantidade de barras (lentidão) sofrendo até capturar o primeiro Break Even Point + Lucro Base.
16. **Trade_Chop_Index**: Quão engasgante fica o Range entre Compra e Target - Medida de falta de direcionalidade limpa.
17. **Order_Fill_Ratio_Prediction**: Risco de ficar a ver navios tentando vender Limit no extremo final antes da reversão brusca (Top Rejection).
18. **Gap_Hit_Frequency**: Ocorrência passiva de TP ou Stop via transição noturna ignorando níveis seguros pré-configurados.
19. **Scaling_Out_Efficiency**: Eficiência ganha vs Risco evitado em realizar partes do contrato gradualmente.
20. **Scaling_In_Efficiency**: A eficácia das agregações Piramidais nos Runnings.

## GRUPO E: COMBINAÇÃO GERAL DE CONTEXTOS E ROBUSTEZ ANALÍTICA (20 MÉTRICAS)
Integração profunda das variáveis situacionais e estabilidade. O verdadeiro gate quantitativo de Overfitting.
1. **Consistency_IS_OOS**: Delta em % entre a performance de Amostra de Treino vs Cego de Caminhada à Frente.
2. **Probability_Of_Backtest_Overfit_PBO**: Chance % das variações da Mesa Gemini serem meramente ruido da máquina de estado super otimizadas.
3. **Deflated_Sharpe_Ratio_DSR**: O verdadeiro Sharpe penalizando fortemente múltiplas tentativas no Gemini.
4. **OOS_Degradation_Score**: Distância da velocidade do Decaying Pós Live Deploy contra a média calculada no Setup Genético Original.
5. **Parameter_Fragility_Score**: Se uma banda mudar 3%, o ganho despenca 80% (Alerta vermelho: Overfit de Parâmetro Fixo).
6. **Library_Stability_Score**: Eficiência estática que a ContextoPro oferece no filtro - Não destrói PnL limpo original.
7. **Regime_Robustness**: Grau de universalização do robô. Sobrevive minimamente (mesmo que com Edge menor mas seguro) aos 6 Regimes distintos?
8. **High_Volatility_Regime_Alpha**: Capturas de cisnes ou escapes limpos e protegidos nos meses de surto no gráfico diário.
9. **Chop_Range_Survival_Score**: Manutenção de Sanidade não escoando caixa em movimentos picotados e esmagadores do Break Even contínuo.
10. **Trend_Capture_Rate**: Frequência de absorver integralmente pernas longas direcionais quando um Regime Direcional Limpo ocorre.
11. **Sector_Dependence_Score**: O Risco Concentricado do setup só rodar na PETR4 ou em Commodities ignorando os 60 tickets variados.
12. **Correlation_To_Macro_Factors**: Risco se as taxas de Juros do BACEN afundarem este PnL simultaneamente.
13. **Entry_Regime_Congruence**: Análise do Sinal cru VS Estado Limpo da Matriz de Entrada - Ele é lifer ou follow-rejection?
14. **Optimal_Baseline_Variance**: Os resultados de laboratório com Ablation - O Setup se vira minimamente desligado da Politica Parametros Pro Defesa?
15. **Rule_Complexity_Penalty**: Penalidade imposta a excesso de Condição Mística da Árvore de Decisão Lógica em um Setup Gerado p/IA. Quanto mais regras, menos Robustez.
16. **Degree_of_Freedom_Drain**: Penalidade por excesso de variáves no Pipeline Universal - Requisitado pela Filosofia de Quant-Risk Aversion.
17. **Edge_Concentration_Gini_Score**: Mede se 80% do Saldo Financeiro PnL depende de apenas 3 grandes acertos milagrosos ou se é massivamente balanceado por centenas das apostas unitárias.
18. **Contextual_Edge_Score**: Potencial de Alpha Gerador exclusivo do Módulo Qualidade, expurgando o Sinal Nu dos Legados.
19. **Asymmetric_Opportunity_Index**: Fator F-Measure de Enxame ou Alvo limpo e isolado nos movimentos do Board Semântico da ContextoGrupoPro.
20. **Synthetic_Data_Survival_Score**: Performance residual do LLM Setups contra os *Ghost Candles* embaralhados matematicamente do ativo no laboratório de distorção de caminho.
