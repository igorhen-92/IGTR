# D+1 LIVE FEEDBACK LOOP (TRACKER O.O.S)

## A REALIDADE COMO TREINAMENTO
A Evolução em Laboratório não tem valor se a estratégia que ganha no papel sangra na corretora pelo escorregamento.

### Requisitos Funcionais de Retroalimentação
- Todo o Push de Registro de Webhook deve salvar `decision_id`, `setup_id`, `trade_box` (range aceitável de Bid/Ask) e `score`.
- O Motor CronJob rodando em Render processará o dia seguinte (D+1).
- Ele captura a vela diária e computa contra a Métrica In-Sample projetada.

### Códigos Oficiais de Divergência Mestre
Se a IA disser que compramos, mas na conta B3 o preço pulou:
* `MISSED_BY_GAP` (Abertura furou o stop/gatilho).
* `FAILED_BY_STOP` (Violinada intraday antes do alvo).
* `REGIME_MISMATCH` (O ContextoGroupPro avisou que Setor morreu, e a IA forçou entrada).

### Consequencia
O banco de falhas do D+1 volta como VARIÁVEL PRIMÁRIA da Fase 0 (Briefing Estatístico) nos Lab. A Inteligência artificial é forçada a "ler seus próprios erros B3".
