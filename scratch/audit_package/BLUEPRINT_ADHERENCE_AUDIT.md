# Blueprint Adherence Audit

| Requisito | Implementação Real | Arquivo | Função/Rota | Tabela | Evidência | Status | Gap | Bloqueia? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Setup Promovido (10 checks)** | Existe no DB, mas faltam trades e P&L | `sovereign.py` | `/promoted` | `setup_versions` | Falta `setup_trades` | FALHO | Falta lastro | SIM |
| **2. Metric Matrix (120 KPIs)** | Matriz não exibe nada, erro de fallback | `sovereign.py` | `/metrics` | `metric_snapshots` | Tabela `metric_snapshots` não existe | FALHO | Tabela ausente | SIM |
| **3. P&L Rastreável** | Usa valor residual/hardcode 38.5k | `sovereign.py` | `/promoted` | N/A | Hardcoded dict | FALHO | P&L fake | SIM |
| **4. Dashboard Segregation** | Não separa dados reais de fallback de forma explícita | `sovereign_cockpit.html` | UI | N/A | Exibe `(PASS)` estático | FALHO | UI Enganosa | SIM |
| **5. Indication Engine Gates** | Bloqueado por trigger manual, mas API envia fallbacks se fosse rodar | `sovereign.py` | `/indication` | `setup_trades` | `setup_trades=0` | PARCIAL | Precisa falhar duro | SIM |
