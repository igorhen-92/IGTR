# IGTR (Intelligent Global Trading Router)

## 📌 Branching Strategy
O versionamento deste projeto segue GitFlow simplificado. 
Abaixo estão as "rodovias" principais de código:

- `main` — **Estável & Bloqueada:** Código comercial pronto para produção. Nada entra aqui sem passar pelos safety gates (Deploy, Testes Passando, Code Review).
- `dev` — **Integração Diária:** Onde todas as features se encontram para homologação.
- `feature/*` — **Trabalho Ativo:** Exemplo: `feature/db-migrations`, `feature/telegram-bot`. Merges ocorrem para a `dev` após testes locais.

## 📌 Padrão de Commits (Semantic Commits)
Sempre assine os commits deixando claro o objetivo da mudança:
- `feat:` — Adiciona nova funcionalidade (ex: `feat: endpoints para dashboard`)
- `fix:` — Resolve um bug ou quebra funcional (ex: `fix: corrige timeout da api_bridge`)
- `refactor:` — Melhorias em código sem mudar o comportamento (ex: `refactor: extrai lógica de logging para arquivo base.py`)
- `docs:` — Alterações puramente em documentação (ex: `docs: atualiza workflow de onboarding no README`)

## 🚀 Onboarding Blindado (Clone to Run)
O ambiente IGTR foi desenhado para ser idempotente e sem conhecimento implícito. Qualquer máquina limpa pode rodar o projeto desde que tenha Python 3.12 e Docker instalados.

**1. Clone & Env:**
```bash
git clone <repo_url>
cd IGTR
cp .env.example .env
```

**2. Instalando Dependências Python (Venv):**
```bash
python -m venv .venv
# (Windows) .\.venv\Scripts\activate
# (Mac/Linux) source .venv/bin/activate
pip install -r requirements.txt
```

**3. Subindo o Ambiente Seguro (Zero-State DB):**
Se for a sua **primeira vez** rodando o projeto ou quiser um DB limpo:
- **No Windows:** `.\scripts\reset_db.ps1`
- **No Linux/Mac:** `bash scripts/reset_db.sh`

Este script sobe o banco, destrói lixos antigos de volume, roda o *Alembic* e comprova que a modelagem Python lê e escreve no banco verdadeiro.

*(Para o dia-a-dia, apenas para ligar/desligar sem focar em wipe, use `start_env` e `stop_env`)*.

**4. Padrões de Código e Lint (Ruff + Black):**
⚠️ **NUNCA DE FIZER PUSH SEM ISSO.** O GitHub Actions barrará sua PR.
Rode o script que formata todo seu código para o padrão global:
- **No Windows:** `.\scripts\format.ps1`
- **No Linux/Mac:** `bash scripts/format.sh`

**5. Qualidade Intransponível:**
Rodar a suite local de testes garante que seu módulo funciona no contexto inteiro.
```bash
pytest tests/
```
