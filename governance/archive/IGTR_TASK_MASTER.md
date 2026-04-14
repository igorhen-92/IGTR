# IGTR TASK MASTER - SOVEREIGN EXECUTION LAYER

## 🚨 BLOCO EMERGENCIAL — RESTAURAÇÃO DO RUNTIME E BI
- [x] Diagnosticar `ImportError: No module named src.core.scheduler` na raiz do .bat.
- [x] Corrigir `start_igtr_sovereign.bat` removendo processos zumbis que travavam o boot.
- [x] Subir o servidor Uvicorn (Porta 8000) com sucesso no Módulo de Execução.
- [x] Abrir Rota Front End e prover captura visual atestando 51 Setups e integridade dos Lotes.

# IGTR SOVEREIGN MASTER TASK (V1)

Este é o arquivo único e central de governança, conforme exigido no Bloco 2.
Localização Oficial: `c:/Users/igorh/OneDrive/Documentos/IGTR/Docs/Audit/IGTR_TASK_MASTER.md`

## 🛑 BLOCO 0 — AUDITORIA DE FALHAS & MODO CONTROLADO
- [x] **Falha Detectada:** Exaustão de recursos de CPU/IO via PowerShell recursion (sub-process locking por leitura de centenas de arquivos de logs sem checkpoint).
- [x] **Correção Aplicada:** Mudado paradigma para "Modo Controlado / Execução Sequencial Step-by-Step". Eliminamos chamadas arriscadas massificadas.
- [x] **Impacto do Crash:** Setup UI renderizava com HTML escapar e painéis em branco (NaN) pela interrupção.
- [x] **Status:** Estável desde a transição do V14 Reality Gate.

## 🚀 BACKLOG V15 — TRADE-DRIVEN E 20 SETUPS REAIS
- [x] Reconstruir compilador métrico atrelado 100% à array física `trades_list` (Nenhum agregador solto).
- [x] Expandir escopo para 20 setups baseados nas séries temporais completas de HDF5 com testes de Stress.
- [x] Implementar fluxo persistido Bi-direcional Telegram ↔ Make ↔ IGTR.
- [x] Refazer Suíte de Auditoria para testes cruzados provando Regra de Retorno = Sum(Trades).

## 🗄️ BLOCO V16 — LAZY LOADING & GESTÃO DO PAYLOAD
- [x] **Identificação do Risco:** Payloads JSON colossais inflando ao enviar listas de trades de 20+ setups síncronos na web.
- [x] **Solução Aplicada:** Separação do resumo `/api/v7/setups` vs roteamento por detalhe em `/api/v7/setups/{id}/trades` com Lazy Load via app_v7.js.
- [x] **Status:** Arquitetura isolada entregue. O Frontend carrega sem lag, e a integridade Trade-Driven provada publicamente via pytest/HDF5 extract.
- [!] **Risco Restante:** Gargalo síncrono do backend ao gerar históricos HDF5 em volume massivo de ativos. Retido para escopo futuro.

## ⚖️ BLOCO V17 — CORREÇÃO GLOBAL E CONTRATO ABSOLUTO
- [x] Refatorar `trade_metrics_compiler.py` para calcular TODAS as métricas (Underwater DD, Frequencias, Payoff absoluto, Sortino).
- [x] Eliminar placeholders das métricas visuais e sintéticas do gerador.
- [x] Construir script de Auditoria em Massa para varrer o DB provando validade item a item.
- [x] Sincronizar UI para sumir com Nulls e N/As.
- [STATUS] Aprovado sem ressalvas. 10 de 10 setups em Lote auditados sob 0% Tolerance.

## 🛡️ BLOCO 1 — AUDITORIA DE STARTUP & DASHBOARD
- [ ] Corrigir dependência de `h5py` no venv local.
- [ ] Atualizar `requirements.txt` com as bibliotecas faltantes.
- [ ] Refatorar `start_igtr_sovereign.bat` para caminhos absolutos.
- [ ] Validar boot completo do Dashboard (Porta 8000).
- [ ] Testar carregamento de dados reais via cURL/RestMethod.

## 📝 BLOCO 2 — TASK MASTER ÚNICO DO PROJETO
- [x] Definir e criar a estrutura do Master Task.
- [x] Unificar pendências de planos de recuperação anteriores.
- [ ] Manter este arquivo como fonte única de verdade a cada turno.

## 📝 BLOCO 3 — EVIDENCE MASTER PADRÃO
- [ ] Criar o Evidence Master em `Docs/Audit/Evidence/IGTR_EVIDENCE_MASTER.md`.
- [ ] Alimentar com os logs do boot e auditoria visual inicial.

## 📁 BLOCO 4 — PASTA ÚNICA DE AUDITORIA
- [x] Criar estrutura `Docs/Audit/`.
- [x] Mover as políticas de organização para o Evidence Master.

## 🔍 BLOCO 5 — AUDITORIA COMPLETA DO SISTEMA
- [ ] Executar o `src/scripts/verify_integrity.py` para detecção de fragilidades.
- [ ] Entregar o relatório de fragilidades por severidade.

## 📊 BLOCO 6 — TRANSPARÊNCIA TOTAL DE SETUPS
- [ ] Mapear as 12 camadas de detalhamento de setups.
- [ ] Refatorar a UI modal para exibir parâmetros reais de regime, stop/alvo e pirâmide.

## 🕯️ BLOCO 7 — TRADE DETAIL REALITY LAYER
- [ ] Ativar a persistência no `real_trades_ledger.json`.
- [ ] Criar a visão de Grid "Reality Layer" no Dashboard.

---
*Histórico de Auditoria Iniciado em: 2026-03-29 22:45*
