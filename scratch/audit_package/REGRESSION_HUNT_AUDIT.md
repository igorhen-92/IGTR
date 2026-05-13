# Anti-Regression Hunt Audit

**Regressão Identificada 1: Mascaramento por Fallback**
- Ocorrência: Rota `/promoted` disfarçando a falta de `metric_snapshots`.
- Ação: Erradicar hardcodes na API.

**Regressão Identificada 2: P&L sem Trade**
- Ocorrência: O P&L do ITUB4 virou folclore de Markdown e hardcode, ao invés de matemática relacional de `setup_trades`.
- Ação: Criar Data Contract rigoroso.
