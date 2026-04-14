# IGTR RECOVERY MASTER TASK V1
*Task List Institucional — Imutável e Acumulativo*

---

## [ ] REC3-DASH-001 — Corrigir clique no detalhe do setup
- **Origem**: Teste real do usuário / Auditoria REC3
- **Owner**: Backend (FastAPI) / Frontend (JS)
- **Prioridade**: P0
- **Severidade**: Crítica
- **Risco**: Cockpit inutilizável para análise profunda
- **Evidência existente**: Clique falha em runtime ou abre aba vazia
- **Evidência faltante**: Prova funcional real com renderização de KPIs e ApexCharts
- **Critério de aceite**: Clicar em qualquer linha do Ranking abre 100% dos detalhes sem erro de console
- **Diretoria**: não | **Conselho**: não
- **Bloqueia dashboard**: sim | **Bloqueia próxima subonda**: sim | **Bloqueia HML**: sim | **Bloqueia PROD**: sim

---

## [ ] REC3-SYNC-001 — Implementar Sync Status Real (Anti-Fake)
- **Origem**: Conselho / Diretoria de Dados
- **Owner**: Backend / SRE
- **Prioridade**: P0
- **Severidade**: Crítica
- **Dependências**: TickIngestionManager integration
- **Risco**: Tomada de decisão baseada em dados defasados (Stale)
- **Evidência existente**: `app.py` retorna `STREAMS_HEALTHY` de forma estática
- **Evidência faltante**: Cabeçalho mudando para LARANJA se delta_t > 5min
- **Critério de aceite**: API `/api/health` valida latência real da última ingestão
- **Diretoria**: não | **Conselho**: não
- **Bloqueio total**: sim

---

## [ ] REC3-FACT-001 — Automação da Fábrica: Loop de 8 Ondas
- **Origem**: Pedro (Diretriz V14)
- **Owner**: Quant / Backend
- **Prioridade**: P0
- **Severidade**: Alta
- **Dependências**: evolutionary_factory.py script logic
- **Risco**: Falta de diversidade e volume de setups para Wave 1.2
- **Evidência existente**: Script manual gera subondas isoladas
- **Evidência faltante**: Log comprovando conclusão automática de 8 ondas (200+ setups)
- **Critério de aceite**: Executar um único comando gera toda a base de setups com diversidade garantida
- **Diretoria**: não | **Conselho**: não
- **Bloqueia próxima subonda**: sim

---

## [ ] REC3-AUDT-001 — Reconciliação Total PnL (XP Custos)
- **Origem**: Auditoria Quant
- **Owner**: Quant / Analytics
- **Prioridade**: P1
- **Severidade**: Grave
- **Risco**: Erro no cálculo de edge líquido real
- **Evidência existente**: Modelo de custo XP implementado no factory
- **Evidência faltante**: Dashboard exibindo decomposição: PnL Bruto - (Slippage + B3 + Corretagem + IR) = PnL Líquido
- **Critério de aceite**: Bater 100% com a calculadora de custos institucionais
- **Diretoria**: não | **Conselho**: não

---

## [ ] REC3-INFR-001 — Plano de Restore Validado (Smoke Test)
- **Origem**: Infra / SRE
- **Owner**: SRE
- **Prioridade**: P2
- **Severidade**: Moderada
- **Risco**: Incapacidade de recuperação pós-crash
- **Evidência existente**: Script `backup_restore.py` existe
- **Evidência faltante**: Log de Auditoria de Restore com sucesso real e retorno do BI
- **Critério de aceite**: Deletar `setups_prod.json`, rodar restore e ver dashboard voltar a funcionar

---

**REGRA DE OURO**: NADA É APAGADO. O sucesso é acumulativo e imutável.
