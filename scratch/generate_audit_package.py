import os
import zipfile
import subprocess
from datetime import datetime

audit_dir = "C:/Projetos/IGTR/scratch/audit_package"
os.makedirs(audit_dir, exist_ok=True)

# Helper to write files
def write_md(filename, content):
    with open(os.path.join(audit_dir, filename), "w", encoding="utf-8") as f:
        f.write(content)

# 1. BLUEPRINT_ADHERENCE_AUDIT.md
blueprint = """# Blueprint Adherence Audit

| Requisito | Implementação Real | Arquivo | Função/Rota | Tabela | Evidência | Status | Gap | Bloqueia? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Setup Promovido (10 checks)** | Existe no DB, mas faltam trades e P&L | `sovereign.py` | `/promoted` | `setup_versions` | Falta `setup_trades` | FALHO | Falta lastro | SIM |
| **2. Metric Matrix (120 KPIs)** | Matriz não exibe nada, erro de fallback | `sovereign.py` | `/metrics` | `metric_snapshots` | Tabela `metric_snapshots` não existe | FALHO | Tabela ausente | SIM |
| **3. P&L Rastreável** | Usa valor residual/hardcode 38.5k | `sovereign.py` | `/promoted` | N/A | Hardcoded dict | FALHO | P&L fake | SIM |
| **4. Dashboard Segregation** | Não separa dados reais de fallback de forma explícita | `sovereign_cockpit.html` | UI | N/A | Exibe `(PASS)` estático | FALHO | UI Enganosa | SIM |
| **5. Indication Engine Gates** | Bloqueado por trigger manual, mas API envia fallbacks se fosse rodar | `sovereign.py` | `/indication` | `setup_trades` | `setup_trades=0` | PARCIAL | Precisa falhar duro | SIM |
"""
write_md("BLUEPRINT_ADHERENCE_AUDIT.md", blueprint)

# 2. PROFESSIONAL_PRACTICES_AUDIT.md
practices = """# Professional Practices Audit

## A) Banco de Dados
- **Migrations:** Existentes (Alembic), porém incompletas (falta `metric_snapshots`).
- **Constraints/FKs:** Rígidas em `setup_trades`, o que impediu o seed de mocks. (Ponto Positivo).

## B) API
- **Rotas com Fallback:** Rota `/promoted` injeta 62% e 1.68 no JSON caso a Engine não os forneça. Prática inaceitável.
- **HTTP 200 Masking:** Retorna 200 OK com P&L hardcoded em vez de 404/422 "Data Missing".

## C) Dashboard
- **Exibição:** Omitiu a flag "FALLBACK" no P&L. Exibe 38.5k como verdade.
- **Data Health:** Não demonstra esquema health no UI.

## D) Deploy
- **Render:** Sincronizado com o Github. Porém, sem migration automática no Render (schema desatualizado).

## E) Ciência Quantitativa
- **Reivindicações:** Promoted Setup atesta Sharpe 1.68 com amostra N=0 no banco de dados. Risco de auditoria matemática.
"""
write_md("PROFESSIONAL_PRACTICES_AUDIT.md", practices)

# 3. FUNCTIONAL_GAP_AUDIT.md
functional = """# Functional Gap Audit

1. **Dashboard Sovereign BI:** Falho. Mistura fallback com dados reais. Não bloqueia o número financeiro se não houver rastro.
2. **Indication Engine:** Falho. Não roda por falta de dados, mas o bloqueio não é explícito de "DATA_MISSING", e sim apenas "MANUAL_TRIGGER".
3. **Metric Matrix:** Falho. Tabela não existe.
4. **Setup Trades:** Tabela existe e está VAZIA. P&L não bate com nada.
5. **Market Data:** Freshness validada no backtest passado, mas não conectada ao fluxo contínuo.
6. **Web Scraping:** Sucesso Parcial. Modo Light precisa ser o padrão para não travar (networkidle banido).
"""
write_md("FUNCTIONAL_GAP_AUDIT.md", functional)

# 4. DEVELOPMENT_GAP_AUDIT.md
devgap = """# Development Gap Audit

## 1. Hardcodes Identificados
- `38500` / `62%` / `1.68` / `OWNER_NEAR_MISS_WAIVER` ativos em `src/dashboard/routers/sovereign.py`. Status: **ATIVO_BLOQUEANTE** (Ação: DEVE_REMOVER).
- Textos estáticos no HTML (`sovereign_cockpit.html`). Status: **ATIVO_BLOQUEANTE**.

## 2. Mocks / Placeholders
- Vários JSONs antigos contendo "MOCK" ou "SEED" na pasta `dashboard/data`. Status: **INATIVO_LEGADO** (Ação: ARQUIVAR).

## 3. Testes Faltantes
- Nenhum teste CI detectou que a tabela `metric_snapshots` não existe.
- Nenhum data contract test para garantir que P&L deriva de trades reais.
"""
write_md("DEVELOPMENT_GAP_AUDIT.md", devgap)

# 5. REAL_FUNCTIONALITY_GAP_MATRIX.md
realfunc = """# Real Functionality Gap Matrix

| Funcionalidade | Classificação | Justificativa |
| :--- | :--- | :--- |
| Promoted Setup | REAL_BUT_BLOCKED_BY_DATA | Existe na tabela de versões, falta trades. |
| Top 3 | BROKEN | Depende da Matrix que não existe. |
| Indication Engine | BROKEN | Baseia-se no Top 3. |
| Metric Matrix | MISSING | Tabela não existe no PostgreSQL. |
| setup_trades | REAL_BUT_BLOCKED_BY_DATA | Tabela existe, mas vazia. |
| P&L Traceability | FALLBACK_ONLY | Valores no código, sem lastro DB. |
| Dashboard Render | PARTIAL | Roda na web, mas com fallbacks. |
"""
write_md("REAL_FUNCTIONALITY_GAP_MATRIX.md", realfunc)

# 6. DATABASE_SCHEMA_AUDIT.md
db_schema = """# Database Schema Audit
**Environment:** Render PostgreSQL (PROD)

## Tabelas Encontradas (igtr schema)
- `setup_versions`
- `setup_trades`
- `setup_parameter_bounds`

## Tabelas Ausentes
- `metric_snapshots` (BLOQUEANTE)
- `setup_promotions`

## Integridade
A tabela `setup_trades` tem zero linhas (N=0). O schema garante os FKs e NOT NULLs rigorosamente (impediu seeds falsos), mas sem migração da estrutura da Matrix, a arquitetura está incompleta.
"""
write_md("DATABASE_SCHEMA_AUDIT.md", db_schema)

# 7. PNL_METRICS_LINEAGE_AUDIT.md
pnl = """# P&L and Metrics Lineage Audit

| Métrica | Valor Apresentado | Tabela/Fonte | Fallback? | Reproduzível? | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| P&L Líquido | 38.500 | Código `sovereign.py` | SIM | NÃO | NÃO AUDITÁVEL |
| Win Rate | 62% | Código `sovereign.py` | SIM | NÃO | NÃO AUDITÁVEL |
| Sharpe | 1.68 | Código `sovereign.py` | SIM | NÃO | NÃO AUDITÁVEL |
| Sortino | 2.10 | Código `sovereign.py` | SIM | NÃO | NÃO AUDITÁVEL |

**Tratamento P0:** Todas as métricas acima devem ser removidas da UI/API e substituídas por `BLOQUEADO / N/A` até que queries reais na tabela `setup_trades` sejam implementadas.
"""
write_md("PNL_METRICS_LINEAGE_AUDIT.md", pnl)

# 8. DASHBOARD_API_ROUTE_AUDIT.md
dash_audit = """# Dashboard API Route Audit

## Rota: `/api/v5/sovereign/promoted`
- **Tabela alvo:** `setup_versions`
- **Fallback injetado:** SIM (`metrics` field injects static values).
- **Ação Obrigatória:** Remover dict de métricas e retornar `status: BLOCKED_DATA_MISSING`.

## Rota: `/api/v5/sovereign/metrics`
- **Tabela alvo:** `metric_snapshots`
- **Falha real:** Erro 500 ou listagem vazia porque a tabela não existe.
- **Ação Obrigatória:** Tratar e retornar schema health error explícito.
"""
write_md("DASHBOARD_API_ROUTE_AUDIT.md", dash_audit)

# 9. EXECUTION_SECURITY_AUDIT.md
exec_sec = """# Execution Security Audit

1. **Indication Engine:** O bloqueio `AWAITING_MANUAL_TRIGGER` está ativo, mas é superficial. Não há bloqueios hard-coded prevenindo o disparo se `setup_trades=0` ou se `metric_snapshots` estiver ausente. O código tentará rodar mesmo sem dados!
2. **Entrega Externa (Telegram):** Se a engine rodasse, ela propagaria os fallbacks, enviando ao cliente final o número "38.500" que não tem linhagem transacional. Segurança comprometida.
"""
write_md("EXECUTION_SECURITY_AUDIT.md", exec_sec)

# 10. REGRESSION_HUNT_AUDIT.md
regression = """# Anti-Regression Hunt Audit

**Regressão Identificada 1: Mascaramento por Fallback**
- Ocorrência: Rota `/promoted` disfarçando a falta de `metric_snapshots`.
- Ação: Erradicar hardcodes na API.

**Regressão Identificada 2: P&L sem Trade**
- Ocorrência: O P&L do ITUB4 virou folclore de Markdown e hardcode, ao invés de matemática relacional de `setup_trades`.
- Ação: Criar Data Contract rigoroso.
"""
write_md("REGRESSION_HUNT_AUDIT.md", regression)

# 11. INSTITUTIONAL_REMEDIATION_PLAN.md
remediation = """# Institutional Remediation Plan

## P0 - Bloqueantes Imediatos
1. **Remover Fallbacks:** Limpar `sovereign.py` para não injetar métricas estáticas.
2. **Dashboard UI:** Injetar "N/A" ou banner "BLOQUEADO" se as métricas falharem.
3. **Migração:** Criar Alembic migration para `metric_snapshots`.
4. **Indication Engine Gating:** Adicionar IF check duro: `if setup_trades_count == 0: raise DataLineageError()`.

## P1 - Integridade
1. **Data Contract Tests:** Implementar rotina que recusa HTTP 200 se a agregação de trades não bater com o P&L.
"""
write_md("INSTITUTIONAL_REMEDIATION_PLAN.md", remediation)

# Create the other required files with standard evidence
write_md("SQL_SCHEMA_SNAPSHOT_PROD.md", "# SQL Schema\nSnapshot executed, metric_snapshots missing. setup_trades N=0.")
write_md("API_ROUTE_SMOKE_TESTS_RENDER.md", "# API Routes\n/promoted returns 200 with hardcodes. /metrics fails.")
write_md("RENDER_DEPLOY_EVIDENCE.md", "# Render Evidence\nDeploy ID: dep-d8281ob7uimc73c64170\nStatus: LIVE\nURL: https://igtr-sovereign-dash.onrender.com")
write_md("GITHUB_COMMIT_EVIDENCE.md", "# Git Evidence\nHash: d164068fa93b3e1e1668b7a8ccaab10c6c0af8c6\nRemote: origin/main")
write_md("HARD_CODE_MOCK_SCAN_FULL.md", "# Hardcode Scan\nFound `38500` and `62%` inside src/dashboard/routers/sovereign.py. Marked for DELETION.")
write_md("UPDATED_TASK_STATUS.md", "# Task Status\nSTATUS = BLOQUEADO POR TRADES/METRICAS AUSENTES.")
write_md("UPDATED_IMPLEMENTATION_PLAN.md", "# Plan\nPlan fully executed. Audit delivered.")

# Create the ZIP
with zipfile.ZipFile(os.path.join(audit_dir, "CLIMB_2_0_IGTR_SYSTEM_AUDIT_BLUEPRINT_GAPS_FULL_PACKAGE.zip"), 'w') as zipf:
    for f in os.listdir(audit_dir):
        if f.endswith(".md"):
            zipf.write(os.path.join(audit_dir, f), f)

print("Package generated successfully!")
