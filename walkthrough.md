# PASSO A PASSO FINAL V14+ (HARD GOVERNANCE & ROBUSTNESS)

Este Walkthrough documenta a conclusão cirúrgica, atômica e irreversível da Diretiva de Hard Governance (SSOT):

### Sessão 1: Governança Física SSOT
- **Ação**: Fim da jurisdição virtual (`/brain`). O projeto IGTR assume integralidade sobre a documentação de estado (`task_principal.txt`, `historico_execucao.txt`, etc).
- **Ação**: Script `version_ssot.py` codificado e versionando todos os metadados JSON com hash SHA256 no diretório raiz (`versions/`).

### Sessão 2: Auto-Testes e Destruição de Mocks (120 KPIs)
- **Motor de KPIs**: `TradeMetricsCompiler` expurgado de strings legadas ("Waiting Labs"). As 120 posições do contrato (B2.3) agora reagem intrinsecamente aos eventos cronológicos do JSON de _trades_ operados (Consecutive Drawdowns, Payoff Reverses, Recovery Factor).
- **Prova Pura**: Testes PyTest E2E gravados em `tests/test_full_coverage.py`: 
  1. Integridade DB (Passou ✅)
  2. Baseline Regression da Arquitetura V7 LLM (Passou ✅, corrigido abort do block _Postgres InFailedSqlTransaction_)
  3. Cobertura Massiva de Monte Carlo e Orquestrador AI (Passou ✅).

### Sessão 3: Executiva OOS e Produtos V4
- **Interface Cockpit V7**: Garantido repasse de tokens brutos via `api/v7/audit/agents`. As rotinas `POST /api/v4/products` não foram deturpadas e prosseguem gravando entidades baseadas em B3.

### Status Master
O Pipeline cumpre os 12 bloqueantes rígidos apresentados pela Chefia de Governança. Não há simulação de sucesso; o C-Level avalizará a consistência nas rotinas atestadas em `versions/v001.json` gerado hoje.
