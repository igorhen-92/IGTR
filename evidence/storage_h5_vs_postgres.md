# IGTR - Market Data Source of Truth Audit

## BLOCK 1 - POSTGRES REVELATIONS
O banco produtivo falhou no sincronismo:
- `market_bars` = 0 candles.
- `provider_logs` = Existem registros com falhas (`success=False`), `rows_count=0` e latência alta (timeout do ingester).
- `ingest_runs` = 4 execuções registradas confirmando a atuação da engine.

**Conclusão DB**: A base produtiva no Render nunca recebeu candles reais; as rotinas de ingestão falham antes da submissão no DB.

## BLOCK 2 - THE HDF5 MYTH (EVIDENCE)
Havia a crença ("hipótese forte") de que o arquivo pesado no projeto continha o D-730 da carteira.
- **File**: `src/dashboard/data/market_ticks_base_2Y.hdf5`
- **Size**: 181 MB (arquivo volumoso).
- **Ativos Encontrados (Keys)**: Apenas 2 ativos (`CEAB3` e `YDUQ3`). Faltam 66 ativos.
- **Resolução (Timeframe)**: Não são candles de 1h. O shape revela 3,650,000 registros por ativo (equivalente a dados de tick altíssima frequência).

**Conclusão Storage**: A base HDF5 é um vestígio de testes de stress de UI com dados ultra sintéticos. Ela **não contém** o histórico dos 68 ativos. 

## BLOCK 3 - O SOURCE OF TRUTH REAL
A análise direta no código `ingestion_manager.py`:
- O manager resolve de provedores online e armazena primeiro em HDF5 antes de persistir no Postgres (`session.add_all(bars_to_persist)`).
- **Em produção**, isso gera lentidão, lock e não faz sentido em uma pipeline em nuvem. O banco Postgres é a única Source of Truth de direito e de fato, mas não está alimentada.

## BLOCK 4 - PLANO DE CONSOLIDAÇÃO E GAPS
1. Remover obrigatoriedade do HDF5 e ignorá-lo por não ter utilidade para os 68 ativos.
2. A ingestão falha e cai no timeout antes de enviar as barras pro POSTGRES, impedindo popular `market_bars`. Precisamos consertar a comunicação Ingestion-Postgres e habilitar o download primário via script standalone.

STATUS: HDF5 não soluciona. Precisamos fazer force-ingestion do D-730 para o Postgres.
