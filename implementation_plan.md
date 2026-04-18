# PLANO DE IMPLEMENTAÇÃO INSTITUCIONAL DO IGTR (PRE-BLUEPRINT ARCH)

Este plano atende rigorosamente as regras da skill `governanca-institucional`. Ele estabelece a Single Source of Truth (SSOT) e padroniza a separação arquitetural do Render para eliminar loops indesejados e impor controle absoluto de processamento e AI.

## Mudanças Propostas

### 0. Governança e SSOT
#### [NEW] `historico_execucao.txt`
Arquivo central registrará todas as auditorias e atualizações Git.
#### [DELETE] Artefatos Concorrentes de Tracking
Os arquivos `task.md`, `walkthrough.md`, `implementation_plan.md` locais do "brain" do assistente serão desativados (ou mantidos puramente forçados na raiz com `_resolved` deletado), adotando a base do workspace (IGTR) como a verdadeira.

### 1. Separação: Web vs Worker vs Cron
#### [MODIFY] `render.yaml`
- Alteração na definição de serviço do Worker para desvincular o `daily_operational_flow` do background service contínuo. 
- Adição de um serviço tipo `cron` encarregado exclusivamente pelo disparo diário.

#### [MODIFY] `src/workers/continuous_worker.py` (ou `main_worker.py`)
- O worker ficará restrito a `poll_for_callbacks`, `listen_incidents`, processando callbacks do processamento local e enviando notificações (Telegram Shadow Mode) **sem entrar no loop fechado de 5 minutos do daily trigger**.

### 2. Evolution Briefing Service
#### [NEW] `src/services/evolution_briefing.py`
Serviço acionado pelo Render-Brain:
- Busca market data e setups; Computa lags.
- Compacta `payload contratual` isolando trades perdedores via SQL analítico.

### 3. Orquestração de LLM & Contratos
#### [NEW/MODIFY] `src/services/ai/ai_orchestrator.py`
- Roteamento nativo: Primary (Gemini) -> Fallback (GPT-4 mini).
- Os 15 contratos estritos (Pydantic models) de execução em 4 fases, shadow execution, blacklist de falhas da biblioteca etc.

### 4. Motor de Evolução 4-Fases na Ponta Local
O Script Pesado Local sincronizará com o Render recebendo via API/DB o Trigger. Utilizando Heartbeat, processará os 68 Ativos por 10 Variantes por 4 Fases completas e devolverá à tabela central PostgreSQL via Callback Autenticado.

---

> [!WARNING]
> **REVISÃO DE GOVERNANÇA SOLICITADA**: Confirme se deseja que os artefatos gerados pelo assistente "brain" sejam expurgados na hora e que o `implementation_plan.md` daqui pra frente passe a ser regido APENAS como arquivo físico no root do Git.
