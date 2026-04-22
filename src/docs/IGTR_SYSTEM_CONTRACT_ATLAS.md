# IGTR SYSTEM CONTRACT ATLAS (V1 - INSTITUCIONAL)

Este Atlas garante visibilidade centralizada (SSOT) sobre o maquinário que providencia a automação, evolução mitigada, dashboarding analítico e tracking físico das realidades do Projeto IGTR Climb.

## 1. Topologia da Arquitetura (HDF5 vs PostgreSQL)
O sistema abraçou uma dualidade canônica:
- **Camada Rápida e Fria (HDF5 & DuckDB)**: Ingestão passiva de Quotes e Ticks de mercado. Ideal para vetores iterativos ultra-velozes no loop HPC. (Onde 2.700 matrizes operam simultaneamente D-730 em menos de 10 minutos).
- **Camada Mestre Relacional Institucional (PostgreSQL Nuvem)**: A camada governamental. `EvolutionHypotheses`, `ExecutionRealityVsSignal` (D+1), e `AIRequestLogs` habitam o PostgreSQL. **Regra de Ouro**: O Cockpit não lê do HDF5, ele só lê dados comprovados em relacional via FastAPI. Tudo que for "Promovido" vira SQL persistente.

## 2. Inventário de Tabelas de Sistema
As tabelas refletem a governança inquebrável, fragmentada em namespaces e schemas vitais:
### 2.1 Schema Quant
- `setups` / `setup_versions`: Baseline de documentação lógica (Setup Docs reais e matriz de identificação com versões congeladas).
- `setup_metrics`: As 120 métricas (Performance, Edge, Drawdowns, Regimes) rastreadas por `version_id`.
- `evolution_waves` / `evolution_variants`: O pipeline das 4 fases mapeadas nas 20 restrições do Contrato Evolutivo. Mantém Hash de Parâmetros de DNA vs Meta da Wave.
- `evolution_hypotheses`: (Remediação de Hardening). Tracker físico do salto OOS gerado pelo IA em cada mutação evolutiva.
- `setup_types_registry`: Definição legal do Produto e regras macro de exposição permitida à família de Setup (Ex: limite em LargeCaps vs MicroCaps).

### 2.2 Schema Ops (Reality Gate)
- `execution_reality_vs_signal`: Tracking exato da presepada da corretora B3. Mede o Slipagge entre o `signal_price` orquestrado e o preenchimento real do Make.com/Telegram (D+1 Engine). Escopo do `Delivery`.
- `system_changes_log`: Registro intocável de metadados das deliberações de IA (Mocks foram expurgados).

### 2.3 Schema AI (Trackers)
- `ai_request_logs`: Registra *21 Parâmetros* da consulta LLM, desde Tokens (IN/OUT) enviados até o provider, hash de payload do setup docs inseridos e fallbacks reais para Gemini vs GPT-4.

## 3. Catálogo de Roteamento (FastAPI Endpoints)
O Frontend em React/VanillaJS restringe sua extração aos endpoints que atestam viabilidade PostgreSQL/SovereignEngine (não flatfiles):
- **Dashboard & Ranking**: `GET /api/v4/dashboard/cockpit` / `GET /api/v4/ranking` (Aderência com métricas dinâmicas agrupadas).
- **Setup Detail (120 Métricas Viewer)**: `GET /api/v4/setup/{setup_id}` (JSON contábil validando o SSOT).
- **Exportação CSV e Auditoria**: `GET /api/v4/setup/{setup_id}/export_csv`.
- **D+1 Reality (Slippage Viewer)**: `GET /api/v4/tracking/dplus1`.
- **Governança IA e Token Traces**: `GET /api/v4/audit/ai_metrics`.

## 4. Camadas TSL (Trading Science Libraries Primitivas)
Os Setups nunca reinventam a roda. Eles injetam obrigatoriamente as instâncias TSL em ordem inquebrantável (conforme `SETUP_DOCUMENTATION_CONTRACT_V1`):
1. **ContextoPro / FiltroMacro**: (Filtragens setoriais, SP500 beta, tendência).
2. **EntradaPro**: Modelos probabilísticos com gatilhos isolados em Edge.
3. **ExitManagerPro**: Múltiplos TP e Tralling Dinâmico OOS.

## 5. Fluxos Institucionais Ativos e Aderência Universal
O IGTR Blueprint obriga os fluxos a terem as seguintes mecânicas 100% integradas:
- **Mesa de Evolução / Lab (Cycle Phase)**: Operante no backend, submetendo Mutações via `real_hpc_evolution.py`, persistindo na matriz de Variantes, com enriquecimento explícito da IA recebendo Contexto e Metrics.
- **Heartbeat & Telemetry (Health)**: Engine disparando testes e subindo pings, mas ainda dependendo de simuladores (Liveness) ao invés de Jobs reais no Celery. **[GAP DETECTADO - A RISCO de "IMPLEMENTADO MAS NÃO TESTADO E2E"]**.
- **Comitê D+1 & Callback Engine**: Recebimentos de Make.com com payload de Slippage mapeado perfeitamente no Backend SQL para retro-learning.

## 6. Owners
Este Atlas é gerido pela Diretoria, Arquitetura e Engenharia de Risco. Arquivos de rascunhos em diretórios obsoletos (`.resolved`, `walkthrough_legado.md`) devem ser rejeitados e substituídos formalmente mediante nova `system_reinforcement_spec`.

---
**STATUS: RATIFICADO POR DIRETORIA**
**DATA:** 2026-04-22
