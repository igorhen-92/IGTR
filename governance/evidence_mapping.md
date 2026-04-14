# IGTR — MAPEAMENTO DE EVIDÊNCIAS (Wave 2.0 Saneamento)

Este documento reconcilia cada bloco do **Task Master** com um artefato de evidência física no sistema de arquivos.

## 🏛️ Governança e Saneamento

| Bloco | Tarefa | Artefato de Evidência | Status |
| :--- | :--- | :--- | :--- |
| **Block A** | Consolidação 72h | `_tmp_md_inventory.txt` (Snapshot) | CONCLUÍDO |
| **Block B** | Estrutura Pasta | `governance/archive/`, `governance/adr/` | CONCLUÍDO |
| **Block C** | Blueprint Audit | `docs/blueprint_alignment/audit_v2.0_blueprint.md` | EM ANDAMENTO |
| **Block D** | ADR Histórico | `governance/adr/0005-wave-1-1-tech-stack.md` ... `0009` | CONCLUÍDO |
| **Block G** | 10 Rodadas Lib | `evidence/library_audit_report.md` | EM ANDAMENTO |
| **Block J-K** | Pareceres | `governance/internal_council_review_w2.md`, `governance/external_sovereign_review_w2.md` | EM ANDAMENTO |

## 🚀 Operacional (Waves 1.7 - 2.0)

| Bloco | Tarefa | Artefato de Evidência | Status |
| :--- | :--- | :--- | :--- |
| **Block M** | Dash Fix | `evidence/log_dashboard_start.txt`, `dashboard_response.txt` | CONCLUÍDO |
| **Block N** | Relatório D+1 | `evidence/daily_reports/2026-04-01.json` | CONCLUÍDO |
| **Block O** | Archive Saneamento | `/governance/archive/` (Conteúdo movido) | CONCLUÍDO |
| **Block P** | Review Module | `src/core/setup_review_manager.py`, `evidence/setup_reviews/consolidated_wave_review.json` | CONCLUÍDO |
| **Block Q** | Telegram real | `evidence/telegram/test_runs.json` | **CONCLUÍDO (Status 200)** |

---

## 🏦 Wave 2.2 Revalidação Institucional (Mandato Executivo)
Esta seção mapeia a revalidação rigorosa dos 66 ativos sob o mandado de 03/04/2026.

| Stage 1 | Pulse 11 | 11-Step Pipeline (Audit Trail) | [Audit DB](file:///c:/Users/igorh/OneDrive/Documentos/IGTR/governance/records/audit_trail.db) | EM EXECUÇÃO |
| Stage 2 | Capital Trace | Granular Ledger (R$ 20k) | [Capital Parquet](file:///c:/Users/igorh/OneDrive/Documentos/IGTR/evidence/backtest/capital_trace_full.parquet) | EM EXECUÇÃO |
| Stage 3 | Métricas 50+ | Dashboard Metric Suite | [Full Metrics CSV](file:///c:/Users/igorh/OneDrive/Documentos/IGTR/evidence/backtest/full_metrics_by_setup.csv) | EM EXECUÇÃO |
| Stage 4 | Trade vs Market | Confronto OHLC vs Trade | [Audit MD](file:///c:/Users/igorh/OneDrive/Documentos/IGTR/evidence/backtest/trade_vs_market_audit.md) | EM EXECUÇÃO |
| Stage 5 | Anti-Overfitting | Walk-Forward / IS-OOS | [Stability CSV](file:///c:/Users/igorh/OneDrive/Documentos/IGTR/evidence/backtest/wfa_stability_report.csv) | EM EXECUÇÃO |
| Stage 6 | Walkthrough | Executive Summary | [Walkthrough](file:///C:/Users/igorh/.gemini/antigravity/brain/b8ad2ed7-7efb-4515-ab02-d7ea11751162/walkthrough.md) | EM ANDAMENTO |

## 🛡️ ISA v7.0 (Institutional Security Architecture)

| Item | Descrição | Artefato | Status |
| :--- | :--- | :--- | :--- |
| **ISA-01** | Hardened Kernel | `governance/isa/kernel_v7.md` | PENDENTE |
| **ISA-02** | Zero-Trust Auth | `governance/isa/auth_audit.json` | PENDENTE |
| **ISA-03** | Immutable Logs | `evidence/isa/immutable_ledger.log` | PENDENTE |

---
*MANDATO CORRETIVO EM PROCESSAMENTO.*
