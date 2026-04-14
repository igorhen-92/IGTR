# IGTR — TEST MATRIX v1

## Status
- Versão: inicial
- Objetivo: mapear testes obrigatórios por domínio, componente e risco
- Diretriz: validar desenvolvimento correto, saúde contínua e segurança para promoção

---

# 1. CATEGORIAS DE TESTE

1. Unitário
2. Integração
3. Contrato
4. Quantitativo
5. Regressão
6. Operacional
7. Smoke
8. Custo/Eficiência
9. Readiness

---

# 2. MATRIZ POR DOMÍNIO

## 2.1 Universe & Instruments
**Testes**
- unicidade de ticker
- market_id válido
- asset_class válida
- universo ativo com itens
- watchlist válida

**Tipo**
- unitário
- integração
- data quality

**Objetivo**
Garantir integridade da cobertura operacional.

---

## 2.2 Market Data
**Testes**
- schema de ingestão
- timestamp ordering
- duplicidade
- missing data
- freshness
- integridade OHLC
- bid/ask consistency
- volume sanity

**Tipo**
- contrato
- integração
- operacional
- health/data quality

**Objetivo**
Garantir que o dado bruto é utilizável e confiável.

---

## 2.3 Market Context
**Testes**
- regime em domínio permitido
- snapshot não vazio
- consistência setor/mercado
- atualização na janela esperada

**Tipo**
- integração
- quantitativo
- data quality

**Objetivo**
Garantir que o contexto agregado não quebre o raciocínio do modelo.

---

## 2.4 Features
**Testes**
- fórmula correta
- range válido
- consistência por timeframe
- feature obrigatória presente
- replay consistente
- comparação com golden datasets

**Tipo**
- unitário
- quantitativo
- regressão

**Objetivo**
Garantir que a base quantitativa do sistema continua íntegra.

---

## 2.5 Radares
**Testes**
- score esperado
- veto esperado
- explicação presente
- breakdown presente quando aplicável
- regressão por radar_version
- comparação com golden scenarios

**Tipo**
- quantitativo
- regressão
- integração

**Objetivo**
Garantir que radar não muda comportamento silenciosamente.

---

## 2.6 Setups
**Testes**
- binding válido
- peso válido
- limiares válidos
- execution mode/frequency válidos
- score consolidado esperado
- replay por setup_version

**Tipo**
- integração
- quantitativo
- regressão

**Objetivo**
Garantir que o setup faz o que promete.

---

## 2.7 Decisions & Rankings
**Testes**
- score final correto
- classificação correta
- ranking ordenado
- rank_change correto
- non_trade correto
- trade_box completo

**Tipo**
- integração
- quantitativo
- smoke funcional

**Objetivo**
Garantir que a decisão é operacionalmente usável.

---

## 2.8 Risk & Capital
**Testes**
- sizing correto
- max risk respeitado
- capital_at_risk atualizado
- kill switch disparando
- exposição não excedida

**Tipo**
- integração
- quantitativo
- readiness

**Objetivo**
Garantir disciplina de capital e proteção operacional.

---

## 2.9 Delivery
**Testes**
- payload correto
- ranking consistente com payload
- envio com sucesso
- fallback de falha
- comando remoto persistido

**Tipo**
- integração
- operacional
- smoke

**Objetivo**
Garantir que o usuário receba informação correta e acionável.

---

## 2.10 Execution & Outcome
**Testes**
- decision → user_action
- user_action → position
- position → closed_trade
- pnl consistente
- execution_quality preenchida quando exigido

**Tipo**
- integração
- operacional

**Objetivo**
Garantir que o ciclo de aprendizado do modelo está fechado.

---

## 2.11 Audit & Lineage
**Testes**
- decisão com lineage
- mudança com change log
- ADR presente para mudança arquitetural crítica
- snapshot presente em rodadas críticas

**Tipo**
- integração
- governança
- readiness

**Objetivo**
Garantir explicabilidade e manutenção segura.

---

## 2.12 Health & Production Readiness
**Testes**
- liveness
- readiness
- pipeline freshness
- data quality mínima
- validation report aprovado
- rollback readiness
- gate crítico bloqueando promoção quando falha

**Tipo**
- operacional
- smoke
- readiness

**Objetivo**
Garantir que produção não dependa de confiança subjetiva.

---

# 3. MATRIZ DE SEVERIDADE

## Crítica
Falha impede produção ou pode corromper decisão:
- market data integrity
- feature formulas críticas
- setup consolidation
- risk limits
- readiness gates

## Alta
Falha compromete usabilidade ou rastreabilidade:
- ranking inconsistente
- Telegram divergente
- lineage ausente
- snapshot ausente

## Média
Falha reduz qualidade, mas não destrói o core:
- breakdown faltando onde não é obrigatório
- relatório secundário ausente

## Baixa
Falha cosmética ou de documentação não crítica

---

# 4. GATES OBRIGATÓRIOS

Nenhuma mudança crítica avança sem:
1. testes críticos aprovados
2. regressão quantitativa aprovada
3. data quality mínima aprovada
4. health mínima aprovada
5. validation report emitido
6. readiness gate aprovado

---

# 5. ARTEFATOS DE TESTE RELACIONADOS

- test_suites
- test_cases
- test_runs
- test_results
- validation_reports
- golden_datasets
- golden_scenarios
- regression_baselines

---

# 7. TESTES ADICIONAIS DO CONTROL PLANE E DA ORQUESTRAÇÃO DE IA

## 7.1 Change Request
- request criada corretamente
- classificação correta
- target_scope válido
- environment_target válido

## 7.2 Review & Approval
- review persistido
- recommendation persistida
- approval/rejection registrada
- conflito de parecer detectado quando aplicável

## 7.3 Setup-as-Configuration
- mudança de peso/limiar gera efeito correto
- publicação em `hml` não afeta `prod`
- publish gera versionamento e change log

## 7.4 Report-as-Configuration
- novo template renderiza corretamente
- blocos corretos aparecem
- próxima rodada usa o template certo
- rollback de template funciona

## 7.5 Promotion / Rollback
- promote controlado
- rollback funcional
- produção bloqueada sem gate
- release em ambiente incorreto é barrado

## 7.6 AI Routing / Fallback / Consensus
- policy escolhe modelo correto
- fallback é executado e logado
- consenso é exigido quando política determina
- IA não consegue pular gate humano/técnico

## 7.7 Mobile-Governed Workflow
- mudança proposta via Telegram/mobile vira change_request
- usuário consegue aprovar/rejeitar
- estado da mudança é refletido no front/canal
