# CLAUDE.md — IGTR (Intelligent Global Trading Router)

Guia para o Claude Code trabalhar neste repositório. Leia antes de alterar código.

## Visão geral

Sistema de trading em Python: ingestão de dados de mercado, cálculo de setups e métricas, opiniões de IA (GPT e Gemini), worker de evolução de parâmetros, relatórios por Telegram e webhooks, e um dashboard web (FastAPI + templates HTML).

- Código principal: `src/`
- Dashboard: `src/dashboard/` (app.py, templates, static)
- Testes: `tests/` (pytest, `pytest.ini` define `testpaths = tests` e `pythonpath = .`)
- Migrações: Alembic (`alembic.ini`)
- Infra: `Dockerfile`, `docker-compose.yml`, `infra/`, `render.yaml`
- CI: `.github/workflows/ci.yml` (sobe um Postgres 15 real) e `main.yml`

## Ambiente

- Python 3.12 (Dockerfile e CI usam 3.12). O render.yaml ainda declara 3.10, o que precisa ser alinhado.
- Instalação: `python -m venv .venv` e depois `pip install -r requirements.txt`.
- Variáveis: copie `.env.example` para `.env`. Nunca commite `.env`.
- Banco: PostgreSQL via `scripts/reset_db.sh` (Linux/Mac) ou `scripts/reset_db.ps1` (Windows). Para uso diário, `start_env` e `stop_env`.

## Comandos

- Formatar e lint (obrigatório antes de qualquer commit): `bash scripts/format.sh` ou `.\scripts\format.ps1` (Ruff + Black).
- Testes: `pytest tests/`
- Dashboard local: `uvicorn src.dashboard.app:app --host 0.0.0.0 --port 8000`
- Worker de evolução: `python -m src.workers.evolution_worker`
- Atualização de dados (cron em produção): `python -m src.core.market_data_updater`

## Convenções

- Commits no formato semântico: `feat:`, `fix:`, `refactor:`, `docs:`.
- Branches: `master` é a branch principal hoje. Trabalhe em `feature/*` ou `docs/*` e abra PR para `master`. Não crie `main` nem `dev` sem decisão do dono.
- Nenhuma mudança vai para `main` sem testes passando e revisão.
- Mudança de comportamento de trading precisa de teste que a cubra. Não altere lógica de setup, score ou decisão para "fazer o teste passar".

## Regras de segurança (importante)

- Não coloque senhas, tokens, chaves de API ou chaves de assinatura no código. Use variáveis de ambiente.
- Não copie valores de `.env`, de logs ou de bancos para arquivos versionados ou para respostas.
- Os bancos `*.db` e os arquivos `.parquet` de backtest são dados de trabalho. Não os altere, apague ou regenere sem pedido explícito.
- Não execute `reset_db` nem scripts de `scripts/` que escrevam em banco sem confirmar o ambiente (`ENV=dev`, `hml` ou `prod`).
- Não faça `push` nem alteração de visibilidade do repositório sem pedido explícito.

## Pastas que não são código

Estas pastas e arquivos são histórico, logs ou saídas de auditoria. Não os use como referência de comportamento atual:

- Raiz: `log.txt`, `err.txt`, `out.txt`, `*_err.txt`, `*_out.txt`, `audit_*.txt`, `proof_*.txt`, `*_report.txt`, `historico_execucao.txt`, `walkthrough.md`
- `tmp/`, `scratch/`, `exports/`
- `src/dashboard/data/**/*.bak`, `*.pre_v*`, `*CORRUPTED*`: backups de setups, não são a fonte de verdade
- `scripts/*_log.txt`, `scripts/*_output.txt`
- `evidence/` e `governance/records/`: evidências de execução

Plano de referência: `IGTR_MASTER_PLAN_V6.md`. Os arquivos `IGTR_RECOVERY_*` são complementares. `IGTR_Runtime_Truth_Reconciliation_V1.md` serve para conferir o que de fato roda, e não para planejar.

## Pendências conhecidas

- `src/core/auth.py` tem usuários, senhas e `SECRET_KEY` fixos no código (marcado com TODO). Migrar para variáveis de ambiente antes de qualquer outra mudança no login.
- `.github/workflows/ci.yml` dispara só em `main` e `dev`, então pushes para `master` não rodam o CI.
- `src/core/webhook_manager.py` tem uma URL de webhook placeholder como padrão.

## Antes de terminar uma tarefa

1. Rode `scripts/format.sh`.
2. Rode `pytest tests/` e mostre a saída real.
3. Liste os arquivos alterados e diga o que cada mudança faz.
4. Não resuma como "passou" sem ter rodado.
