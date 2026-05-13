# Functional Gap Audit

1. **Dashboard Sovereign BI:** Falho. Mistura fallback com dados reais. Não bloqueia o número financeiro se não houver rastro.
2. **Indication Engine:** Falho. Não roda por falta de dados, mas o bloqueio não é explícito de "DATA_MISSING", e sim apenas "MANUAL_TRIGGER".
3. **Metric Matrix:** Falho. Tabela não existe.
4. **Setup Trades:** Tabela existe e está VAZIA. P&L não bate com nada.
5. **Market Data:** Freshness validada no backtest passado, mas não conectada ao fluxo contínuo.
6. **Web Scraping:** Sucesso Parcial. Modo Light precisa ser o padrão para não travar (networkidle banido).
