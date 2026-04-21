# MATRIX OFICIAL IGTR (V2)
**SSOT: SOURCE OF TRUTH (Setup x Library x Version x Order x Status)**

## Tabela Magna de Fluxo de Execução Universal
Qualquer setup gerado deve ESTRITAMENTE obedecer à chamada linear (1 a 13) e subsequentes validações em laboratório.

| Ordem | Biblioteca | Setup Target | Versões Aprovadas | Status | Nível de Autoridade (Fronteira) |
|---|---|---|---|---|---|
| 1 | `AdaptadorMercadoPro` | ALL | 1.0.0 | PROD_READY | Adaptar tick, lote, custos. Nao opera. |
| 2 | `PerfilEstrategiaPro` | ALL | 1.0.0 | PROD_READY | Declarar doutrina. Nao avalia grafico. |
| 3 | `SinaisPro` | MÚLTIPLOS (19 MÉTODOS) | 2.0.0 (Vectorized) | LAB_MIGRATION | Detectar oportunidade C-Bound. Não aprova trade. |
| 4 | `MacroContextoPro` | ALL | 1.0.0 | PROD_READY | Ler risco externo (IBOV/DI). Não altera stop. |
| 5 | `ContextoGrupoPro` | ALL | 1.0.0 | PROD_READY | Ler Sector Momentum. Não entra na boleta. |
| 6 | `ContextoPro` | ALL | 1.0.0 | PROD_READY | Regime local (Tendencia, Choque). |
| 7 | `QualidadePro` | ALL | 1.1.0 | PROD_READY | Agregar sinal e contexto (Bayesiano). Não define Budget. |
| 8 | `AvaliacaoPro` | ALL | 1.1.0 | PROD_READY | Veredito Final (AllowTrade). |
| 9 | `PoliticaRiscoPro` | ALL | 1.2.0 | PROD_READY | Matemática ATR em Exposição Financeira Absoluta BRL. |
| 10 | `PoliticaParametrosPro`| ALL | 1.0.0 | PROD_READY | Design Geométrico (SL, TP). Não gera saida em tempo real. |
| 11 | `ExecucaoPro` | ALL | 2.0.0 | PROD_READY | State Machine viva com IDEMPOTÊNCIA e Persistencia em Cache. |
| 12 | `SaidasPro` | ALL | 1.0.0 | PROD_READY | Monitor de Fragilidade (Killswitches). Não grava Webhook. |
| 13 | `RegistrosPro` | ALL | 2.1.0 (V2_JSON) | PROD_READY | Criador OFICIAL do Legacy Payload JSON pro Make.com/Telegram. |
| 14 | `RobustezPro` | EVOL_LAB ONLY | 1.0.0 | LAB | VaR OOS Montecarlo & Deflated Sharpe. |
| 15 | `OverfitPro` | EVOL_LAB ONLY | 0.8.0 | DESIGN_PHASE | PBO Calculation. |
| ... | `Ablation/Pesquisa` | EVOL_LAB ONLY | 0.8.0 | DESIGN_PHASE | - |

## Matrix Setup x Projeto
A Arquitetura garante o isolamento Multiprojeto. A execução exige um `project_id`. O Mapeamento base 1:
- **Project_ID:** `B3_SW_15K` (B3 Swing Trade 2-5 dias) -> Executa as 13 Libs com filtros de liquidez diária.
- **Project_ID:** `B3_DT_AGG` (B3 Day Trade Agressivo) -> Executa as 13 libs priorizando Custos de Tick (AdaptadorMercadoPro agressivo).
