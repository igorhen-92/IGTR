# IGTR — PIPELINE CATALOG v1

## Status
- Versão: inicial
- Objetivo: detalhar os pipelines oficiais do IGTR
- Diretriz: suportar uso pessoal inicial e evolução para venda de setups e do programa, com multi-mercado e multi-setup

---

# 1. PADRÃO DE DOCUMENTAÇÃO DE PIPELINE

Cada pipeline deve ter:
- nome
- objetivo
- owner primário
- trigger
- frequência
- inputs
- transformações
- outputs
- tabelas afetadas
- consumidores
- testes aplicáveis
- health checks aplicáveis
- falhas esperadas
- estratégia de retry/fallback
- critério de aceite

---

# 2. PIPELINES OFICIAIS

## 2.1 Pipeline: Universe & Instruments

**Objetivo**  
Manter universo de ativos, mercados e watchlists atualizados.

**Owner primário**  
Diretor de Dados de Mercado

**Trigger**  
Manual / agendado / alteração de cobertura

**Frequência**  
Baixa frequência

**Inputs**
- cadastro de mercados
- cadastro de instrumentos
- regras de cobertura
- watchlists

**Transformações**
- validação de identificadores
- validação de market scope
- classificação de liquidez
- associação universo ↔ instrumento

**Outputs**
- markets
- instruments
- universes
- universe_instruments
- watchlists
- watchlist_items

**Consumidores**
- decision engine
- ranking
- delivery
- monitoramento

**Testes**
- unicidade
- instrumento sem mercado
- universo vazio indevido
- watchlist inválida

**Health**
- ativos sem market_id
- ativos sem classificação mínima
- watchlists operacionais vazias

**Falhas esperadas**
- duplicidade
- cadastro incompleto
- inconsistência de escopo

**Retry/Fallback**
- reprocessamento manual controlado

**Critério de aceite**
- universo consistente e consumível pelos pipelines seguintes

---

## 2.2 Pipeline: Market Data Ingestion

**Objetivo**  
Ingerir dados brutos de mercado de qualquer provider.

**Owner primário**  
Diretor de Dados de Mercado

**Trigger**  
Agendado / streaming / on-demand

**Frequência**
- histórica: batch
- swing: conforme timeframe
- intraday: contínua ou alta frequência

**Inputs**
- providers
- market data payloads
- provider metadata

**Transformações**
- validação de schema
- mapeamento para entidade canônica
- validação temporal
- tagging por market_id, instrument_id, source_type

**Outputs**
- market_bars
- quote_snapshots
- trade_events
- book_snapshots
- ingest_runs
- pipeline_runs
- system_logs

**Consumidores**
- feature engine
- replay
- intraday state
- data quality

**Testes**
- schema tests
- timestamp ordering
- duplicidade
- completeness
- freshness

**Health**
- atraso por provider
- taxa de erro de ingestão
- gaps de série
- volume nulo inesperado

**Falhas esperadas**
- provider offline
- payload inválido
- lacuna temporal

**Retry/Fallback**
- retry por lote
- fallback para provider alternativo quando aplicável
- marcação de degradação

**Critério de aceite**
- dados persistidos e íntegros para consumo posterior

---

## 2.3 Pipeline: Market Context

**Objetivo**  
Materializar contexto agregado de mercado e setor.

**Owner primário**  
Diretor de Dados de Mercado

**Trigger**  
Agendado

**Frequência**
- swing: 15m / 1h / diário
- intraday: janela configurável

**Inputs**
- índices
- dados setoriais
- fluxos agregados
- dados macro quando disponíveis

**Transformações**
- classificação de regime
- cálculo de força relativa setorial
- cálculo de rotação
- consolidação de scores de contexto

**Outputs**
- market_context_snapshots
- sector_context
- calc_runs
- pipeline_runs

**Consumidores**
- PRS
- força relativa
- ranking
- setup fit

**Testes**
- regime em domínio permitido
- snapshot não vazio
- consistência entre mercado e setor

**Health**
- contexto desatualizado
- regime ausente
- divergência de snapshot

**Critério de aceite**
- contexto disponível e coerente para feature/radar layers

---

## 2.4 Pipeline: Feature Calculation

**Objetivo**  
Calcular feature sets reutilizáveis e versionados.

**Owner primário**  
Diretor de Engenharia Quantitativa

**Trigger**  
Agendado / incremental / on-demand

**Frequência**
- conforme execution interval
- pode coexistir por setup family

**Inputs**
- market_bars
- quote_snapshots
- trade_events/book_snapshots quando aplicável
- market_context_snapshots
- feature_catalog
- feature_set config

**Transformações**
- cálculo por grupo de feature
- normalização de outputs
- versionamento
- cache em Redis quando aplicável

**Outputs**
- features
- feature_sets
- calc_runs
- pipeline_runs
- system_logs

**Consumidores**
- radar engine
- replay
- quant integrity

**Testes**
- fórmula
- range
- consistência por timeframe
- golden datasets
- regressão por feature version

**Health**
- feature faltante
- feature fora de faixa
- calc_run atrasado
- feature_set inconsistente

**Falhas esperadas**
- dependência de contexto ausente
- market data incompleto
- fórmula inconsistente

**Retry/Fallback**
- reprocessar janela
- rebaixar status do run
- bloquear setup dependente

**Critério de aceite**
- features completas e corretas para os setups ativos

---

## 2.5 Pipeline: Radar Signal Generation

**Objetivo**  
Transformar feature sets em sinais especializados.

**Owner primário**  
Diretor de Engenharia Quantitativa

**Trigger**  
Após feature calculation / sob demanda

**Inputs**
- features
- feature_sets
- radars
- radar_versions
- parâmetros de radar

**Transformações**
- cálculo de score
- confidence
- veto_flag
- explicação
- decomposition quando aplicável

**Outputs**
- radar_signals
- prs_components
- radar_component_breakdown
- pipeline_runs

**Consumidores**
- decision engine
- ranking
- auditoria
- replay

**Testes**
- score esperado
- veto esperado
- explicação presente
- breakdown coerente
- regressão por radar_version

**Health**
- radar sem explicação
- score fora de faixa
- ausência de radar obrigatório

**Critério de aceite**
- sinais íntegros, explicáveis e vinculados ao feature_set correto

---

## 2.6 Pipeline: Setup Consolidation & Decision

**Objetivo**  
Consolidar radares conforme setup versionado e gerar decisão.

**Owner primário**  
Diretor de Governança Operacional

**Trigger**  
Agendado conforme execution_configs

**Inputs**
- setup_versions
- setup_radar_bindings
- radar_signals
- risk profiles
- capital states
- universe selection

**Transformações**
- score final
- classificação
- aplicação de vetos
- geração de trade box
- ranking
- não-operar
- asset state update

**Outputs**
- decision_runs
- decisions
- ranking_snapshots
- non_trade_rankings
- asset_states
- position_sizing_outputs
- pipeline_runs

**Consumidores**
- Telegram
- front mobile futuro
- user actions
- reports
- replay

**Testes**
- ranking
- classificador
- veto global
- trade box
- consistência com setup_version

**Health**
- run sem decisão
- ranking vazio
- action_type inválido
- state inconsistente

**Critério de aceite**
- decisões operacionais consistentes e usáveis

---

## 2.7 Pipeline: Risk & Capital Control

**Objetivo**  
Aplicar regras de risco e capital sobre as decisões.

**Owner primário**  
Diretor de Custo Sistêmico e Alocação de Capital

**Trigger**  
Após decisão / sob atualização de posição

**Inputs**
- decisions
- risk_profiles
- capital_states
- positions abertas
- correlação e exposição

**Transformações**
- sizing
- bloqueio por limite
- atualização de capital at risk
- disparo de kill switch

**Outputs**
- capital_states
- position_sizing_outputs
- kill_switch_events
- system_logs

**Testes**
- sizing correto
- limite respeitado
- kill switch dispara
- exposição atualizada

**Health**
- capital state desatualizado
- sizing incoerente
- bloqueio não refletido em decisão

**Critério de aceite**
- o sistema nunca recomenda posição em desacordo com suas políticas formais

---

## 2.8 Pipeline: Delivery & Interaction

**Objetivo**  
Entregar ranking, alertas e relatórios ao usuário e registrar sua interação.

**Owner primário**  
Diretor de Produto e Mobile Decisioning

**Trigger**  
Após decisão / alertas event-driven / comandos de usuário

**Inputs**
- decisions
- ranking_snapshots
- non_trade_rankings
- report templates
- remote_commands

**Transformações**
- renderização de payload
- envio de mensagem
- captura de ação/resposta
- persistência de snapshots

**Outputs**
- report_snapshots
- user_actions
- alerts
- remote_commands (status update)
- system_logs

**Testes**
- payload correto
- consistência ranking ↔ relatório
- envio
- fallback
- comando remoto processado

**Health**
- mensagem não enviada
- relatório divergente da decisão
- comando remoto pendente sem execução

**Critério de aceite**
- o usuário recebe informação consistente e consegue agir sobre ela

---

## 2.9 Pipeline: Execution & Outcome Tracking

**Objetivo**  
Fechar o ciclo entre decisão, ação humana e resultado real.

**Owner primário**  
Diretor de Governança Operacional

**Trigger**  
Após user_action / atualização de posição / encerramento

**Inputs**
- user_actions
- decisions
- positions
- dados de execução real

**Transformações**
- abertura de posição
- atualização de posição
- encerramento
- cálculo de pnl
- cálculo de qualidade de execução

**Outputs**
- positions
- closed_trades
- execution_quality
- system_logs

**Testes**
- decision → action
- action → position
- position → close
- pnl coerente

**Health**
- posição sem decisão de origem
- fechamento inconsistente
- execution quality ausente

**Critério de aceite**
- cada decisão operacional pode ser ligada ao desfecho real

---

## 2.10 Pipeline: Audit, Lineage & Snapshot

**Objetivo**  
Garantir explicabilidade e rastreabilidade ponta a ponta.

**Owner primário**  
Diretor de Processos, Produto e Documentação Técnica

**Trigger**  
Transversal, em todos os runs relevantes

**Inputs**
- ingest runs
- calc runs
- decision runs
- report generation
- changes log
- ADRs

**Transformações**
- gerar lineage
- gerar snapshots
- consolidar logs de mudança
- manter contexto de execução

**Outputs**
- data_lineage
- system_snapshots
- governance_decisions
- system_changes_log
- architecture_decision_records

**Testes**
- lineage presente
- snapshot gerado
- logs de mudança presentes

**Health**
- componente crítico sem lineage
- decisão sem snapshot
- mudança sem registro

**Critério de aceite**
- qualquer decisão ou mudança pode ser auditada

---

## 2.11 Pipeline: Test Governance

**Objetivo**  
Executar e registrar testes automatizados.

**Owner primário**  
Diretor de QA, Replay e Validação

**Trigger**  
Mudança de componente / pipeline / build / agendamento

**Inputs**
- test_suites
- test_cases
- golden_datasets
- golden_scenarios
- regression_baselines
- versão do sistema

**Transformações**
- execução de testes
- comparação com baselines
- consolidação de resultados
- geração de validation report

**Outputs**
- test_runs
- test_results
- validation_reports

**Testes do próprio pipeline**
- suite sem case
- result sem run
- report sem referência de versão

**Health**
- cobertura insuficiente
- falhas críticas repetidas
- report não gerado

**Critério de aceite**
- mudança crítica não fica sem validação automatizada

---

## 2.12 Pipeline: Health & Production Readiness

**Objetivo**  
Avaliar saúde do sistema e decidir se uma versão pode ser promovida.

**Owner primário**  
Conselheiro de Produção e Resiliência

**Trigger**  
Contínuo / pré-promoção / pós-deploy

**Inputs**
- component health
- pipeline health
- data quality
- validation reports
- rollout status

**Transformações**
- consolidar saúde
- consolidar prontidão
- marcar gates aprovados/reprovados
- bloquear promoção se necessário

**Outputs**
- component_health_checks
- pipeline_health_checks
- data_quality_checks
- production_readiness_gates
- alerts

**Testes**
- gate reprovando build ruim
- health ruim gerando alerta
- produção bloqueada sem readiness

**Critério de aceite**
- promoção só ocorre se os gates críticos estiverem aprovados

---

# 3. OBSERVAÇÕES DE ESCALABILIDADE

Este catálogo já nasce orientado para:
- uso pessoal inicial;
- expansão para day trade e swing trade;
- expansão para múltiplos mercados;
- venda futura de setups;
- venda futura da plataforma;
- manutenção assistida por IA com segurança.

---

# 4. PRÓXIMO PASSO

Depois deste documento, o próximo artefato prioritário é a:
**Test Matrix**

---

# 5. PIPELINES ADICIONAIS DO CONTROL PLANE E DA IA

## 5.1 Pipeline: Change Request Intake
Objetivo: transformar proposta vinda do mobile em mudança formal.
Owner: Diretor de Produto e Mobile Decisioning

### Processo ponta a ponta
1. usuário propõe mudança
2. sistema cria `change_request`
3. request recebe escopo e ambiente alvo
4. request entra em fila de revisão

### Testes
- request criada corretamente
- status inicial válido
- target_scope preenchido

### Health
- requests sem owner
- requests pendentes demais
- classificação ausente

---

## 5.2 Pipeline: Change Review & Classification
Objetivo: classificar a mudança e coletar pareceres.
Owner: Diretor de Processos, Produto e Documentação Técnica

### Classificações
- configuração segura
- composição modular
- engenharia nova

### Testes
- classificação atribuída
- review registrado
- recommendation válida

---

## 5.3 Pipeline: Setup Configuration Publish
Objetivo: publicar mudança de setup sem alterar código quando possível.
Owner: Diretor de Governança Operacional

### Outputs
- nova setup_version
- updated execution config
- system_changes_log

---

## 5.4 Pipeline: Report Template Publish
Objetivo: publicar novo template de relatório.
Owner: Diretor de Produto e Mobile Decisioning

### Outputs
- report_template_versions
- snapshots futuros refletindo a nova versão

---

## 5.5 Pipeline: Promotion / Rollback
Objetivo: promover homologação para produção ou reverter.
Owner: Diretor de Infraestrutura, SRE e Operação

### Processo ponta a ponta
1. release_request aprovado
2. readiness gate consultado
3. promote em `prod`
4. monitoramento pós-publish
5. rollback se necessário

---

## 5.6 Pipeline: AI Routing
Objetivo: selecionar modelo por tarefa.
Owner: Diretor de Inovação, IA e Vantagem Competitiva

### Testes
- policy aplicada
- fallback registrado
- custo/log persistido

---

## 5.7 Pipeline: AI Consensus
Objetivo: obter consenso entre modelos em tarefas críticas.
Owner: Diretor de Inovação, IA e Vantagem Competitiva

### Testes
- consenso persistido
- parecer anexado a change_request quando exigido

---

## 5.8 Regra geral
Todos os pipelines adicionados nesta revisão devem respeitar:
- separação `hml` / `prod`
- trilha de mudança
- testes
- health
- owner formal
