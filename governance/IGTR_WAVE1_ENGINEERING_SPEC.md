# IGTR WAVE 1: ENGINEERING SPEC (MECÂNICA SOBERANA)
**Data:** 11 de Maio de 2026
**Status Oficial:** SPEC APROVADA PARA IMPLEMENTAÇÃO

---

## FASE 1 — Auditoria da Spec
A documentação foi auditada e reescrita para não deixar brechas mecânicas. Foram adicionados controles estritos de idempotência, soft deletes e logs de trilha (*audit trail*) em todas as tabelas. Nenhuma transição implícita ou deleção em cascata crítica foi mantida.

---

## FASE 2 — Hardening das 16 Tabelas Soberanas

A fundação relacional impõe que **todas as entidades críticas** (setups, lineages, mutations, promotions) possuam os campos obrigatórios: `id` (UUIDv4 PK), `created_at`, `updated_at`, `deleted_at` (Soft Delete obrigatório), `owner_id` (quem criou/modificou) e `version` (optimistic concurrency lock). 

**Proibições:** `ON DELETE CASCADE` automático é vetado nas tabelas secundárias de setup para evitar *Lineage Orphan*.

### Matriz Soberana (PostgreSQL)
1. **`setup_products`**: `product_id` (PK), `ticker_base`, `currency`.
2. **`setup_types`**: `type_id` (PK), `product_id` (FK), `logical_name`.
3. **`setup_instances`**: `instance_id` (PK), `type_id` (FK), `capital_allocation`, `max_drawdown_limit`.
4. **`setup_versions`**: `version_id` (PK), `instance_id` (FK), `status` (Enum), `parameters_jsonb`, `parent_version_id` (FK, nulo apenas para Seed), `owner_id`.
5. **`setup_lineage`**: `lineage_id` (PK), `parent_version_id` (FK), `child_version_id` (FK), `generation_depth`, `mutation_reason`, `evidence_ref` (FK). *Check Constraint:* Proibido lineage circular.
6. **`setup_policies`**: `policy_id` (PK), `instance_id` (FK), `allowed_regimes_jsonb` (JSON Contract Validation), `min_liquidity`.
7. **`setup_state_transitions`**: `transition_id` (PK), `version_id` (FK), `old_state`, `new_state`, `reason`, `owner_id`, `evidence_ref`.
8. **`setup_ai_audits`**: `audit_id` (PK), `version_id` (FK), `prompt_version`, `model_version`, `payload_hash`, `verdict` (Enum), `confidence`, `rationale`.
9. **`setup_evidence_registry`**: `evidence_id` (PK), `version_id` (FK), `markdown_content`, `ipfs_hash` (Unique Constraint), `status`.
10. **`setup_backtest_runs`**: `run_id` (PK), `version_id` (FK), `slippage_model`, `start_time`, `end_time`, `seed`, `reproducibility_hash`.
11. **`setup_metric_snapshots`**: `snapshot_id` (PK), `run_id` (FK), `metric_name`, `metric_value`, `source_of_truth_hash`.
12. **`setup_regime_snapshots`**: `regime_id` (PK), `product_id` (FK), `volatility_regime`, `trend_regime`, `timestamp`.
13. **`setup_promotions`**: `promotion_id` (PK), `version_id` (FK), `promoted_by` (Owner ID FK), `evidence_ref` (FK Obrigatório), `timestamp`.
14. **`setup_freeze_events`**: `freeze_id` (PK), `version_id` (FK), `trigger_metric`, `trigger_value`, `owner_id`.
15. **`setup_rollback_events`**: `rollback_id` (PK), `reverted_version_id` (FK), `target_version_id` (FK), `evidence_ref` (FK), `reason`.
16. **`setup_mutation_jobs`**: `job_id` (PK), `status`, `target_instance_id` (FK), `idempotency_key` (Unique Index), `correlation_id`.

---

## FASE 3 — State Machine Enforcement

**Enum Formal Obrigatório:** `CREATED`, `QUEUED`, `MUTATING`, `BACKTESTING`, `VALIDATING`, `AI_REVIEW`, `HUMAN_REVIEW`, `READY_FOR_PROMOTION`, `PROMOTED`, `REJECTED`, `FROZEN`, `ROLLED_BACK`, `ARCHIVED`.

**Mecânica Rigorosa:** A tabela `setup_state_transitions` atua como o Ledger Inviolável. É estritamente **proibido o update direto** na coluna `status` da `setup_versions`. A única forma de alterar o estado de um Setup é consumindo um Service Singleton que obriga os campos: `(old_state, new_state, reason, owner_id, evidence)`. 

---

## FASE 4 — Migrations e Models

*   **Alembic migrations:** Serão sequenciadas com prioridade absoluta para a fundação (`products`, `types`, `instances`), seguidas pelo core (`versions`, `lineage`, `policies`), e terminando com a malha operacional (`transitions`, `evidence`, `backtests`).
*   **SQLAlchemy Models:** Deverão utilizar *mixins* para garantir `deleted_at` e `owner_id`.
*   A implementação não tentará remover o banco local existente, mas forçará a adoção da nova modelagem através de schema-checks (ex: `pytest schema`).

---

## FASE 5 — Mutation Engine Hardening

**Regras de Geração:**
- **Seed Determinística & Replayability:** A mutação deve derivar de `hash(parent_version_id + timestamp_floor)`. 
- **Anti-Clone & Deduplicação:** Antes de comitar a versão filha, o `parameters_jsonb` é submetido a um SHA-256 (`idempotency_key`). Se a chave já existir para a *Instance*, a mutação é descartada silenciosamente.
- **Limites Institucionais:** Respeito absoluto aos tetos de simultaneidade (max mutations por ativo). Cancelamento permitido apenas via Dead Letter Queue.

---

## FASE 6 — Backtest Engine Hardening

**Contrato Real:**
- A métrica NÃO pode existir sem a amarração do `backtest_run_id`.
- **Trade List Obrigatória:** O output do Backtest não devolve apenas o "Lucro". Ele exige a persistência de um Trade List para revalidação externa.
- **Sem Fantasy Fills:** O slippage, *partial fill* e spread deverão emular a liquidez do livro da B3; execuções otimistas no pavio extremo (High/Low) são estritamente negadas pela *Liquidity Constraint*.
- **Reproducibility Hash:** A configuração de spread/comissão compõe o hash imutável atrelado ao registro do Run.

---

## FASE 7 — AI Audit Contract

- **Input Mínimo e Contexto:** A IA não recebe lixo, mas apenas o delta métrico.
- **Guardrails e Payload Hash:** O `payload_hash` garante rastreabilidade do que a IA avaliou.
- **Verdict Enum Formal:** `APPROVE_FOR_REVIEW`, `REJECT`, `FREEZE_RECOMMENDED`, `ROLLBACK_RECOMMENDED`, `NEEDS_MORE_DATA`. 
*(Proibido transitar para `HUMAN_REVIEW` sem Verdict persistido, Confidence Score numérico, e Rationale de 50+ caracteres).*

---

## FASE 8 — Evidence Registry Hardening

- Uma *Promotion* sem `evidence_ref` disparará um `IntegrityError` nativo no PostgreSQL. 
- Um DB entry (`evidence_id`) sem conteúdo referencial em `markdown_ref` será invalidado. Todas as justificativas operacionais têm lastro fotográfico inalterável.

---

## FASE 9 — Event Bus / Job Orchestration

Eventos engatilhados via Padrão *Outbox* (Tabela ou Tópico Assíncrono):
- `setup.mutation.requested` / `setup.backtest.started` / `setup.promoted` / `setup.frozen`.
- **Orquestração Estrita:** Todo evento emitido detém um `correlation_id` (amarra a requisição original), e `causation_id` (o evento pai).
- **DLQ:** Falhas repetidas são escoadas para a *Dead Letter Queue* e o status repousa em `ARCHIVED`.

---

## FASE 10 — Test Matrix Obrigatória

Para atestar o Hardening do código, a matriz E2E validará os seguintes comportamentos bloqueantes:
1. `test_schema_fk_integrity` (Proíbe orphans).
2. `test_state_invalid_transition` (Garante que BACKTESTING não pule para PROMOTED).
3. `test_orphan_child` & `test_lineage_circular` (Proíbe recursões infinitas).
4. `test_mutation_reproducibility` & `test_duplicate_mutation` (Trava clones via Hash).
5. `test_no_fantasy_fill` & `test_evidence_required` (Garante constraints restritivas de banco).

---

## FASE 11 — Implementation Backlog

### P0 — Bloqueante (Sem isso, a Wave 1 morre)
- **Migrations Alembic** (Criar arquivos SQL/Python).
- **Enums e SQLAlchemy Models** (Esqueleto completo das 16 tabelas com mixins de auditoria).
- **State Transition Service** (A API inquebrável de controle de status).
- **Lineage Constraints e Evidence Registry** (A base estrutural da hereditariedade).

### P1 — Necessário (Correntes Funcionais)
- **Mutation Engine** (Implementação do Anti-Clone Hash e Replayability).
- **Backtest Contract** (Adaptar motor de avaliação para vetar fantasy fills e forçar Slippage B3).
- **AI Audit Persistence** (Integrar Endpoint vivo no State Machine).
- **Metric Snapshots & Event Bus**.

### P2 — Robustez Operacional
- DLQ (Tratamento de falhas e Retries).
- Relatórios automatizados do D+1 e Health Checkers expandidos.

### P3 — Evolução Visual e Automação
- Automação da próxima Wave (Cron avançado).
- Cockpit Controls & UI de aprovação Humana (*Owner Approve* Button).

---

## FASE 12 — Status Final Institucional

**SPEC APROVADA PARA IMPLEMENTAÇÃO**

O blueprint teórico foi blindado com constraints matemáticas e comandos SQL protetivos (PKs, UUIDs, Soft Deletes, Anti-Clones e Bloqueios em Cascata). Estamos destravados para iniciar a codificação técnica sequencial (Início pelo P0 do Backlog). Nenhuma simulação irresponsável foi liberada; a Wave 1 está matematicamente cercada.
