# ADR 0001: Initial Technology Stack and Architectural Foundation for IGTR

- **Status**: Approved / Under Revision
- **Date**: 2026-03-19
- **Author**: Chief Architect (AI Assistant)
- **Governance Context**: 
  - Directly linked to [Master Blueprint v5](file:///c:/Users/igorh/OneDrive/Documentos/IGTR/Docs/IGTR_MASTER_BLUEPRINT_FINAL_v5_EXPANDED.md)
  - Aligned with [Phase 0 PRD](file:///c:/Users/igorh/OneDrive/Documentos/IGTR/Docs/Fase_0_Fundacao_v2.md)

## Context

The IGTR project requires a robust, modular, and production-ready foundation. This ADR establishes the core technical choices, ensuring strict governance and scalability from Day 0.

## Decision

We have decided to use the following architectural and technical foundation:

### 1. Environments & Configuration
- **Runtime**: **Python 3.12** (Stable) is the mandatory version for Phase 0.
- **Environment Separation**: Explicit support for `hml` (homologation) and `prod` (production).
- **Configuration**: Managed via `.env` files and environment variables. No code execution shall assume a single environment; all layers must be environment-aware.
- **Isolation**: `hml` and `prod` must remain strictly isolated in terms of data and execution.

### 2. Market Data Provider Layer
- **Initial Provider**: Yahoo Finance (`yfinance`) will be used as the initial provider for historical and daily data.
- **Provider Abstraction**: A strictly abstract `BaseProvider` layer will be implemented to ensure the system is decoupled from specific vendors.
- **Future State**: The architecture must be ready to swap or add real-time providers (e.g., Cedro, MetaTrader) without altering core business logic.

### 3. Database & Persistence
- **Core Engine**: Postgres (PostgreSQL 15) for relational and audit data.
- **Driver**: **psycopg (v3)** with binary extension for modern SQLAlchemy 2.0 support.
- **Hot Layer / Cache**: Redis (7-alpine) for real-time snapshots and state.
- **Migrations**: **Alembic** is the mandatory tool for all database migrations and schema evolution.
- **Future Scaling**: The database layer is prepared for a future move to **TimescaleDB** for time-series optimization, avoiding implementation-induced lock-in.

### 4. Logging & Observability
- **Structured Logging**: All logs must be emitted in **JSON format** for automated parsing and monitoring.
- **Correlation**: Every execution must include a unique `correlation_id`.
- **Granularity**: Logs must be tagged and searchable by `pipeline_run_id` and `decision_run_id` to ensure per-execution auditability.

### 5. AI Orchestration Layer (Planned)
- **Multi-Model Support**: The system will support an orchestration layer capable of using multiple LLMs (GPT, Gemini, Kimi) via API.
- **Governance**: Implementation of **Routing**, **Fallback**, and **Consensus** policies to ensure IA logic is safe and cost-effective.
- **Constraint**: IA will never promote or execute critical changes without formal human/technical gates.

### 6. Testing Strategy
- **Unit Tests**: Mandatory for all logic, models, and utility functions.
- **Integration Tests**: Focus on DB persistence, provider connectivity, and service interactions.
- **Pipeline Tests**: End-to-end validation of each pipeline defined in the [Pipeline Catalog](file:///c:/Users/igorh/OneDrive/Documentos/IGTR/Docs/IGTR_Pipeline_Catalog_v2_EXPANDED.md).
- **Regression & Goldens**: Mandatory use of **Golden Datasets** and **Regression Baselines** to prevent quantitative deterioration across versions.

### 7. Configuration Layer
- **Type-Safe Design**: Use `pydantic-settings` for environment-driven, type-safe configuration.
- **Dynamic Overrides**: Support for dynamic parameters (stored in DB/Redis) that can override static `.env` values without redeploying.
- **Control Plane Ready**: The config layer must expose hooks for the **Control Plane** to adjust operational parameters (e.g., weights, thresholds) in real-time.

### 8. Application Layering & Decoupling
- **Architecture**: Strict **Layered/Hexagonal** approach:
  - `Data Layer`: Providers and ORM models (infrastructure).
  - `Domain Layer`: Business logic, feature calculation, and strategy engines (pure logic).
  - `Interface Layer`: API, Telegram Bot, and Control Plane hooks (interaction).
- **Statelessness**: Services must be stateless where possible to facilitate horizontal scaling and worker-based execution.
- **Control Plane Integration**: Every layer must be observable and provide standard interfaces for Control Plane orchestration.

## Alternatives Considered

- **Node.js**: Dismissed due to the maturity of the Python quant/data ecosystem.
- **MongoDB**: Dismissed as relational structure is critical for governance.
- **Hard-coded Config**: Forbidden; all configs must be environment-driven.

## Consequences

- Strict alignment with institutional-grade governance.
- High readiness for production rollout (Phase 7).
- Full auditability of decisions and data lineage.
- Modular path for AI-assisted maintenance.
