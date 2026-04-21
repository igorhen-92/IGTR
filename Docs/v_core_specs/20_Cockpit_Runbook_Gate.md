# COCKPIT CONTRACT & RUNBOOK (RENDER 24/7 CLOUD)

## TOPOLOGIA CLOUD-FIRST - IGTR INSTITUCIONAL
Todo processamento transacional e governal VIVE NO RENDER.
A Workstation do Evolution Worker não armazena verdade, estritamente executa *Brute-Force Matemático* (Engines de Array Pandas 19 sinais e GPU PyTorch) sobre fila Postgre SQL e envia callback.

## OBRIGAÇÕES DE WEB E CRON (RENDER)
1. **Web Dashboard:** UI Flask/FastApi + SQLAlchemy. Observabilidade de `Status Pipeline`, `Freshness`, `Machine State`.
2. **Cron Diário:** Job oficial que chama o `D+1 Live Feedback` Loop. 

## PROMOTION GATE E APPROVAL MATRIX (LAB -> SHADOW -> PROD)
O C-Level do Cockpit aprova trades que a AI sugere.
- **LAB:** Rodam Mutações Nativas Local GPU. Vivem em métricas O.O.S.
- **SHADOW:** Setup ganha Tracking Ativo e consome Database de "Mocks de Telegram/Make". Passa para D+1 Review. Zero Exposição Cash.
- **PROD:** Status Imutável. A `RegistrosPro` tem autorização de selo Real Webhook.

## INCIDENT AND RECOVERY (Worker Crash)
Se o Worker local GPU fritar:
**Política de Retry:** O banco do Render marcará `job_id` pendente há mais de x minutos para `TIMEOUT_ORPHAN`. Na restauração do Worker, o Node assume jobs de timeout limpando cache assíncrono. Lock DB Skipped impede sobreposição de mutações.
