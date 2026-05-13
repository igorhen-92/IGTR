# Real Functionality Gap Matrix

| Funcionalidade | Classificação | Justificativa |
| :--- | :--- | :--- |
| Promoted Setup | REAL_BUT_BLOCKED_BY_DATA | Existe na tabela de versões, falta trades. |
| Top 3 | BROKEN | Depende da Matrix que não existe. |
| Indication Engine | BROKEN | Baseia-se no Top 3. |
| Metric Matrix | MISSING | Tabela não existe no PostgreSQL. |
| setup_trades | REAL_BUT_BLOCKED_BY_DATA | Tabela existe, mas vazia. |
| P&L Traceability | FALLBACK_ONLY | Valores no código, sem lastro DB. |
| Dashboard Render | PARTIAL | Roda na web, mas com fallbacks. |
