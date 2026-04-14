# IGTR — PLANO DE TRANSIÇÃO RENDER (Wave 2.1)
Data: 2026-04-02
Responsável: Antigravity AI — Infra/SRE

## ☁️ Estratégia de Deploy
Para transitar o IGTR do ambiente local para o **Render.com**, a estratégia focará na conteinerização e persistência de dados HDF5.

### 📦 Containerization (Docker)
- **Base**: `python:3.11-slim`
- **Dependencies**: Instalação oficial via `pip install -r requirements.txt`.
- **HDF5 Volumes**: Utilização de Render Disk (Persistent Storage) para a base de 2Y de ticks.

### 🌐 Endpoints
- **Dashboard**: Web Service exposto via `streamlit run src/dashboard/app.py`.
- **API**: Uvicorn/FastAPI para gatilhos externos e auditoria de sinais.
- **Cron Jobs**: Execução agendada do `daily_report_generator.py` às 18:00 BRT.

### 🔐 Segurança
- Variáveis de ambiente configuradas no Dashboard do Render (Secrets).
- Bloqueio de portas de depuração.

---

# IGTR — PLANO DE INTEGRAÇÃO MCP (Estratégia de Ferramentas)
Data: 2026-04-02
Responsável: Antigravity AI — Inovação/Tooling

## 🛠️ Model Context Protocol (MCP)
Integração do IGTR com o ecossistema de ferramentas externas via MCP.

### 🎯 Ferramentas Prioritárias
1. **GitHub MCP**: Sincronismo automático de artefatos de evidência para repositórios privados de auditoria.
2. **Slack/Telegram MCP**: Notificações bidirecionais (Input de decisão do usuário via chat).
3. **Database MCP**: Interface unificada para DuckDB/Supabase em transição.

### 📊 Fluxo de Dados
O IGTR atuará como um `MCP Resource Provider`, expondo sinais e estados de setups para assistentes de IA e ferramentas de terceiros de forma segura.
