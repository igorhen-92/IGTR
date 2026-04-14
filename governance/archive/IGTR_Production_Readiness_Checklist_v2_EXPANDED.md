# IGTR — PRODUCTION READINESS CHECKLIST v1

## Status
- Versão: inicial
- Objetivo: consolidar os critérios mínimos para promoção segura do IGTR a produção

---

# 1. GOVERNANÇA

- [ ] mudança registrada em `system_changes_log`
- [ ] decisão arquitetural crítica registrada em `architecture_decision_records` quando aplicável
- [ ] owner do componente identificado
- [ ] impacto classificado
- [ ] aprovação necessária registrada

---

# 2. DADOS

- [ ] provider documentado
- [ ] schema validado
- [ ] freshness mínima atendida
- [ ] data quality checks críticos aprovados
- [ ] gaps críticos conhecidos tratados ou aceitos formalmente
- [ ] lineage presente para entidades críticas

---

# 3. FEATURES E RADARES

- [ ] features críticas testadas
- [ ] golden datasets aprovados
- [ ] golden scenarios aprovados
- [ ] regressão quantitativa aprovada
- [ ] radar breakdown presente quando exigido
- [ ] setup_version referenciado corretamente

---

# 4. DECISÃO E RISCO

- [ ] decision_runs funcionando
- [ ] ranking consistente
- [ ] trade_box consistente
- [ ] risk profile válido
- [ ] sizing funcionando
- [ ] kill switch validado

---

# 5. DELIVERY

- [ ] Telegram ou canal ativo funcionando
- [ ] payload consistente com decisão
- [ ] alertas configurados
- [ ] fallback mínimo definido

---

# 6. OBSERVABILIDADE

- [ ] system_logs emitidos
- [ ] component_health_checks ativos
- [ ] pipeline_health_checks ativos
- [ ] alerts configurados
- [ ] dashboard/visão mínima de saúde definida

---

# 7. TESTES

- [ ] suites críticas executadas
- [ ] casos críticos aprovados
- [ ] validation report gerado
- [ ] smoke test end-to-end aprovado
- [ ] replay mínimo aprovado quando aplicável

---

# 8. OPERAÇÃO

- [ ] runbook mínimo disponível
- [ ] rollback path definido
- [ ] canário definido quando aplicável
- [ ] freeze operacional previsto
- [ ] remote_commands governados

---

# 9. CUSTO E RETENÇÃO

- [ ] retenção configurada
- [ ] storage growth aceitável
- [ ] custo de observabilidade aceitável
- [ ] custo de dados aceitável para a fase atual

---

# 10. CRITÉRIO FINAL

A promoção para produção só é permitida quando:
- todos os itens críticos estiverem marcados;
- o Production Readiness Report estiver aprovado;
- o Conselheiro de Produção e Resiliência não tiver veto aberto.

---

# 12. ITENS ADICIONAIS DE CONTROL PLANE E IA

## 12.1 Change Management
- [ ] `change_request` criado
- [ ] classificação da mudança feita
- [ ] reviews relevantes registrados
- [ ] approval actions registradas

## 12.2 Setup-as-Configuration
- [ ] mudança de setup publicada em `hml`
- [ ] versionamento gerado
- [ ] efeito validado antes de promote

## 12.3 Report-as-Configuration
- [ ] template versionado
- [ ] renderização validada
- [ ] relatórios consistentes com decisão

## 12.4 Environments
- [ ] `hml` e `prod` separados
- [ ] parâmetros por ambiente validados
- [ ] release atual do ambiente conhecida

## 12.5 AI Orchestration
- [ ] routing policy definida
- [ ] fallback policy definida
- [ ] consensus policy definida quando necessário
- [ ] uso de IA registrado
- [ ] IA não está promovendo sem gate

## 12.6 Promotion / Rollback
- [ ] release request aprovado
- [ ] promote validado
- [ ] rollback path testado
- [ ] observação pós-promote definida
