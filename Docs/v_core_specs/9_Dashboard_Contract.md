# SPEC 9: DATA CONTRACT DASHBOARD (INSTITUTIONAL TELEMETRY)

O UI/UX abandona a esfera de "Display Passivo" e sobe para o patamar C-Level Dashboard / Telemetria Quant Ativa.

## 1. O Contrato de Alocação de Risco
O Dashboard expõe um Mapa de Calor de Risco (Risk Map). O Endpoint mapeia o comprometimento fracionado de Margin da Estratégia nas 4 Faixas Macro:
- Setores Concentrados (Ex: Carga agressiva em Materiais Básicos/VALE).
- Overexposure Alertas Ativos.

## 2. Contrato de Assimetria D+1 (Mesa de Controle Restritiva)
O Dashboard consome as taxas de anomalia mapeadas por `Live Feedback`.
A tela exige atitude Humana Perante `EDGE_DECAY = FATAL`. Opções de Interação Pura Via API:
- `FREEZE_SETUP`: Pausa execuções futuras no Ativo Sangrando mas deixa saídas livres.
- `FORCE_VETO_PROMOTE`: Envia ordem explícita para o Gemini destruir a versão legada em Prod e forçar o Evolution Core a gerar Variantes IMEDIATAMENTE Baseadas nos Logs Vermelhos mapeados no dia.

## 3. Streaming Telemetry e Dashboard Latency Protocol
Adoção estipulada de Contratos de Web Sockets / SSE (Server-Sent-Events) para o Painel acompanhar preenchimento via OMS em milissegundos nas fases de testes SHADOW, confirmando a Latência de Order-Hacking sem delay HTML nativo de API Rest.
