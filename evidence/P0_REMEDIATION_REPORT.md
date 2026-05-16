# IGTR P0 Remediation Report

## 1. Resumo Executivo
A plataforma Soberana IGTR passou por uma auditoria P0 devido à violação crítica de integridade identificada no Setup `v1.2.3-ITUB4`. O setup estava sendo renderizado no dashboard sem lastro transacional real e operando sem base auditable de métricas, o que configura um *Hard Reality Gate NO-GO*.

**Status Pós-Remediação:** O ecossistema está agora sanitizado, os fallbacks foram exterminados, e os contratos de linhagem foram fortificados através da injeção das 13 cláusulas rígidas no motor institucional e no Dashboard Soberano.

## 2. Ações Executadas (ROTA B)
A ROTA B (Rebaixamento) foi a escolhida para a remediação imediata, garantindo a suspensão imediata das falsas métricas até a reexecução verídica do backtest (Rota A). As seguintes ações foram concluídas:

1. **Limpeza de Seeds Fake**: Foram identificadas "seeds" não institucionais na base de dados (`igtr.setup_trades`). Estes foram expurgados via script de contingência.
2. **Setup ITUB4 Quarentenado**: O Setup `v1.2.3-ITUB4` foi explicitamente atualizado para o estado de quarentena `PROMOTION_QUARANTINED`.
3. **Hard Block em `/promoted`**: O endpoint `sovereign.py` foi alterado para abortar com `HTTP 422` e razão `BLOCKED_MISSING_TRADE_LINEAGE` ou `BLOCKED_MISSING_METRIC_SNAPSHOT` ao se deparar com anomalias de lastro.
4. **Hard Block em `/metrics`**: O contrato de métricas e matrizes passou a exigir obrigatoriamente um registro no model `igtr.metric_snapshots`.

## 3. Estrutura de Banco de Dados Solidificada
O modelo SQLAlchemy `MetricSnapshot` foi criado e o esquema de migração (`9ac74df6042d_create_metric_snapshots.py`) foi aplicado na base Postgres produtiva (Render). 
Este modelo abrange todos os 39 atributos mapeados na arquitetura "120-KPI", assegurando:
- Rastreabilidade via `metric_snapshot_id`.
- Hashes imutáveis (`source_trade_list_hash`, `source_market_data_hash`).
- Isolamento de impacto via `spread_impact`, `slippage_impact` e `total_cost`.

## 4. O Indication Engine P0 (13 Clauses)
O motor `generate_top3_indications` foi travado e agora não despacha sinais no Telegram se o setup atual violar qualquer dos seguintes domínios contratuais de governança:
- Existência da Matriz de Métricas e Snapshots.
- Falsidade de Waiver (`WAIVER_NOT_AUDITABLE`).
- Datação e Stale Market Data (`STALE_MARKET_DATA`).
- Bloqueio Operacional Sistêmico (`OPERATIONAL_FREEZE_ACTIVE`).
- Ausência de Registro Transacional (`ZERO_TRADES`).

## 5. Próximos Passos (Fase 6.1)
- O setup `v1.2.3-ITUB4` necessita ser alimentado por um **Real-Market Backtest** com injeção transacional completa para que retorne ao estado `PROMOTED`.
- Monitoramento da UI do Dashboard para a leitura adequada dos HTTP 422 Errors implementados, que agora refletem a placa "NÃO AUDITÁVEL".
