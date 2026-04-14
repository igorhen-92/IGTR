# IGTR — DATA DICTIONARY INICIAL

## Status
- Versão: inicial
- Objetivo: transformar a Seção 6 do Master Blueprint em referência operacional de dados
- Escopo: tabelas principais do IGTR
- Papel deste documento: reduzir ambiguidade de implementação e servir de base para Pipeline Catalog, Test Matrix e PRDs de fase

---

# 1. PADRÃO DE DOCUMENTAÇÃO

Cada tabela deve possuir:
- objetivo
- domínio
- owner primário
- origem
- pipeline de alimentação
- consumidores principais
- frequência de atualização
- retenção
- campos críticos
- testes aplicáveis
- health checks aplicáveis
- riscos conhecidos

Cada campo crítico deve possuir:
- nome
- tipo lógico
- obrigatoriedade
- definição semântica
- regra de preenchimento
- impacto se vier inconsistente

---

# 2. TABELAS PRINCIPAIS

## 2.1 instruments

**Domínio**  
Universe & Instruments

**Objetivo**  
Representar os ativos cobertos pelo IGTR.

**Owner primário**  
Diretor de Dados de Mercado

**Origem**  
Cadastro inicial e atualizações de cobertura

**Pipeline de alimentação**  
Pipeline de Universe & Instruments

**Consumidores principais**  
universes, watchlists, market data, rankings, execution

**Frequência**  
Sob demanda / baixa frequência

**Retenção**  
Longa

**Campos críticos**
- `ticker`: identificador principal do ativo
- `setor`: usado em força relativa e contexto setorial
- `ativo`: indica se o papel está coberto operacionalmente
- `liquidity_profile`: classificação operacional de liquidez

**Testes aplicáveis**
- unicidade de ticker
- presença de setor
- consistência de status ativo/inativo

**Health checks aplicáveis**
- ativos sem setor
- ativos ativos sem benchmark
- liquidez não classificada

---

## 2.2 universes

**Objetivo**  
Definir conjuntos formais de ativos analisáveis.

**Owner primário**  
Diretor de Governança Operacional

**Consumidores**  
decision_runs, rankings, watchlists

**Campos críticos**
- `nome`
- `versão`
- `ativo`

**Testes**
- universo sem nome
- universo ativo sem itens associados

---

## 2.3 watchlists

**Objetivo**  
Representar listas operacionais, shortlist e listas especiais.

**Owner primário**  
Diretor de Produto e Mobile Decisioning

**Consumidores**  
ranking, monitoring, níveis-chave

**Campos críticos**
- `tipo`
- `escopo`
- `ativo`

**Testes**
- watchlist ativa vazia quando não deveria
- tipo inválido

---

## 2.4 market_bars

**Domínio**  
Market Data

**Objetivo**  
Persistir candles normalizados.

**Owner primário**  
Diretor de Dados de Mercado

**Origem**  
Providers e ingestão de dados históricos/tempo real

**Pipeline**  
Ingestão de Mercado Bruto

**Consumidores**  
feature engine, replay, relatórios, backtest

**Frequência**  
Conforme timeframe

**Retenção**  
Média a longa, conforme timeframe

**Campos críticos**
- `instrument_id`
- `timeframe`
- `timestamp`
- `open`
- `high`
- `low`
- `close`
- `volume`

**Testes**
- OHLC consistente
- timestamp ordering
- ausência de duplicidade por instrumento+timeframe+timestamp

**Health**
- atraso de ingestão
- gaps na série
- candles com volume nulo inesperado

---

## 2.5 quote_snapshots

**Objetivo**  
Persistir snapshots operacionais de preço e spread.

**Owner primário**  
Diretor de Dados de Mercado

**Consumidores**  
estado quente, liquidez, intraday, delivery

**Campos críticos**
- `last_price`
- `bid`
- `ask`
- `spread`
- `timestamp`

**Testes**
- bid <= ask
- spread não negativo
- timestamp válido

**Health**
- snapshots desatualizados
- spread absurdo
- ausência de atualização em horário operacional

---

## 2.6 trade_events

**Objetivo**  
Persistir eventos de trade quando disponíveis.

**Owner primário**  
Diretor de Dados de Mercado

**Consumidores**  
microestrutura, pressão compradora/vendedora, footprint

**Retenção**  
Curta a média

**Campos críticos**
- `price`
- `quantity`
- `timestamp`

**Testes**
- preço positivo
- quantidade positiva
- timestamp ordering

---

## 2.7 book_snapshots

**Objetivo**  
Persistir dados de book quando disponíveis.

**Owner primário**  
Diretor de Dados de Mercado

**Consumidores**  
book imbalance, liquidez, footprint

**Retenção**  
Curta

**Campos críticos**
- `depth_level`
- `bid_price`
- `ask_price`
- `bid_size`
- `ask_size`

**Testes**
- depth_level válido
- bid_price <= ask_price
- sizes não negativos

---

## 2.8 market_context_snapshots

**Domínio**  
Market Context

**Objetivo**  
Persistir contexto agregado do mercado.

**Owner primário**  
Diretor de Dados de Mercado

**Consumidores**  
PRS, regime, ranking, força relativa

**Campos críticos**
- `index_reference`
- `index_direction`
- `volatility_regime`
- `liquidity_regime`
- `risk_regime`

**Testes**
- snapshot completo
- valores de regime em domínio permitido

**Health**
- contexto ausente em janelas esperadas
- regime inválido

---

## 2.9 sector_context

**Objetivo**  
Persistir contexto por setor.

**Owner primário**  
Diretor de Dados de Mercado

**Consumidores**  
força relativa setorial, rotação de capital

**Campos críticos**
- `setor`
- `relative_strength`
- `rotation_score`

---

## 2.10 features

**Domínio**  
Features

**Objetivo**  
Persistir features calculadas e versionadas.

**Owner primário**  
Diretor de Engenharia Quantitativa

**Origem**  
Feature Engine

**Pipeline**  
Cálculo de Features

**Consumidores**  
Radar Engine, replay, quant integrity

**Campos críticos**
- `instrument_id`
- `timestamp`
- `timeframe`
- `feature_group`
- `feature_name`
- `feature_value`
- `feature_version`
- `feature_set_id`

**Testes**
- faixa válida por feature
- presença de feature obrigatória por setup
- versionamento consistente

**Health**
- feature ausente
- valores fora de faixa
- calc_run falho

---

## 2.11 feature_sets

**Objetivo**  
Agrupar features calculadas em um conjunto lógico versionado.

**Owner primário**  
Diretor de Engenharia Quantitativa

**Consumidores**  
radar_signals, replay, baselines

**Campos críticos**
- `nome`
- `versão`
- `ativo`

---

## 2.12 feature_catalog

**Objetivo**  
Documentar formalmente cada feature.

**Owner primário**  
Diretor de Processos, Produto e Documentação Técnica

**Consumidores**  
engenharia, QA, manutenção assistida

**Campos críticos**
- `feature_name`
- `descrição`
- `fórmula`
- `dependências`

---

## 2.13 radars

**Objetivo**  
Catalogar radares do sistema.

**Owner primário**  
Diretor de Engenharia Quantitativa

**Consumidores**  
radar_versions, setup_radar_bindings

---

## 2.14 radar_versions

**Objetivo**  
Versionar a lógica de cada radar.

**Owner primário**  
Diretor de Engenharia Quantitativa

**Campos críticos**
- `radar_id`
- `version`
- `status`

**Testes**
- unicidade por radar+version
- status válido

---

## 2.15 radar_signals

**Objetivo**  
Persistir sinais gerados por radares.

**Owner primário**  
Diretor de Engenharia Quantitativa

**Consumidores**  
Decision Engine, replay, auditoria

**Campos críticos**
- `instrument_id`
- `radar_version_id`
- `raw_score`
- `normalized_score`
- `confidence`
- `veto_flag`
- `explanation_json`

**Testes**
- score em faixa
- explanation não vazia
- veto coerente

**Health**
- sinal sem explicação
- normalized_score ausente
- feature_set inexistente

---

## 2.16 prs_components

**Objetivo**  
Persistir decomposição do PRS.

**Owner primário**  
Diretor de Engenharia Quantitativa

**Consumidores**  
explicação estratégica, relatórios

---

## 2.17 radar_component_breakdown

**Objetivo**  
Persistir breakdown de contribuição de radar.

**Owner primário**  
Diretor de Engenharia Quantitativa

---

## 2.18 setups

**Objetivo**  
Catalogar setups existentes.

**Owner primário**  
Diretor de Governança Operacional

---

## 2.19 setup_versions

**Objetivo**  
Persistir versões de setup.

**Owner primário**  
Diretor de Governança Operacional

**Campos críticos**
- `setup_id`
- `version`
- `execution_mode`
- `default_interval`
- `min_score_to_enter`
- `weights_json`
- `veto_rules_json`

**Testes**
- versionamento consistente
- execution mode válido
- pesos e regras presentes

---

## 2.20 setup_radar_bindings

**Objetivo**  
Ligar setup versionado a radar versionado.

**Owner primário**  
Diretor de Governança Operacional

**Testes**
- binding sem radar inválido
- peso coerente
- veto_capable válido

---

## 2.21 execution_configs

**Objetivo**  
Persistir configuração operacional por setup.

**Owner primário**  
Diretor de Governança Operacional

**Campos críticos**
- `execution_interval`
- `mode`
- `active`

---

## 2.22 decision_runs

**Objetivo**  
Registrar cada rodada de decisão do sistema.

**Owner primário**  
Diretor de Backend e Plataformas

**Consumidores**  
decisions, rankings, reports, replay

**Campos críticos**
- `setup_version_id`
- `execution_interval`
- `execution_mode`
- `run_status`

---

## 2.23 decisions

**Objetivo**  
Persistir decisão consolidada por ativo.

**Owner primário**  
Diretor de Governança Operacional

**Campos críticos**
- `score_final`
- `classificacao`
- `action_type`
- `trade_box_json`
- `explanation_json`

**Testes**
- score/classificação coerentes
- action_type válido
- trade_box completo quando aplicável

---

## 2.24 ranking_snapshots

**Objetivo**  
Persistir ranking de oportunidades por rodada.

**Owner primário**  
Diretor de Produto e Mobile Decisioning

**Campos críticos**
- `ranking_position`
- `score_final`
- `rank_change`

---

## 2.25 non_trade_rankings

**Objetivo**  
Persistir ranking de não operar.

**Owner primário**  
Diretor de Governança Operacional

---

## 2.26 asset_states

**Objetivo**  
Persistir lifecycle do ativo.

**Owner primário**  
Diretor de Governança Operacional

**Campos críticos**
- `state`
- `source`

---

## 2.27 risk_profiles

**Objetivo**  
Persistir políticas de risco.

**Owner primário**  
Diretor de Custo Sistêmico e Alocação de Capital

---

## 2.28 capital_states

**Objetivo**  
Persistir estado agregado de capital e exposição.

**Owner primário**  
Diretor de Custo Sistêmico e Alocação de Capital

---

## 2.29 position_sizing_outputs

**Objetivo**  
Persistir sizing sugerido por decisão.

**Owner primário**  
Diretor de Custo Sistêmico e Alocação de Capital

---

## 2.30 kill_switch_events

**Objetivo**  
Registrar travas e bloqueios sistêmicos.

**Owner primário**  
Diretor de Governança Operacional

---

## 2.31 user_actions

**Objetivo**  
Persistir ação humana sobre decisão.

**Owner primário**  
Diretor de Governança Operacional

---

## 2.32 positions

**Objetivo**  
Persistir posição aberta.

**Owner primário**  
Diretor de Governança Operacional

---

## 2.33 closed_trades

**Objetivo**  
Persistir trade encerrado e seu resultado.

**Owner primário**  
Diretor de Engenharia Quantitativa

---

## 2.34 execution_quality

**Objetivo**  
Persistir qualidade de execução real.

**Owner primário**  
Diretor de Produto e Mobile Decisioning

---

## 2.35 providers

**Objetivo**  
Catalogar providers disponíveis.

**Owner primário**  
Diretor de Dados de Mercado

---

## 2.36 ingest_runs

**Objetivo**  
Persistir execução da ingestão.

**Owner primário**  
Diretor de Dados de Mercado

---

## 2.37 calc_runs

**Objetivo**  
Persistir execuções de cálculo.

**Owner primário**  
Diretor de Engenharia Quantitativa

---

## 2.38 pipeline_runs

**Objetivo**  
Persistir execução transversal de pipelines.

**Owner primário**  
Diretor de Backend e Plataformas

---

## 2.39 system_parameters

**Objetivo**  
Persistir parâmetros versionados.

**Owner primário**  
Diretor de Segurança e Governança

---

## 2.40 remote_commands

**Objetivo**  
Persistir comandos remotos ao sistema.

**Owner primário**  
Diretor de Produto e Mobile Decisioning

---

## 2.41 system_logs

**Objetivo**  
Persistir logs estruturados.

**Owner primário**  
Diretor de Infraestrutura, SRE e Operação

---

## 2.42 alerts

**Objetivo**  
Persistir alertas emitidos.

**Owner primário**  
Diretor de Infraestrutura, SRE e Operação

---

## 2.43 report_snapshots

**Objetivo**  
Persistir payloads de relatórios enviados.

**Owner primário**  
Diretor de Produto e Mobile Decisioning

---

## 2.44 data_lineage

**Objetivo**  
Persistir rastreabilidade entre entidades e suas origens.

**Owner primário**  
Diretor de Dados de Mercado

---

## 2.45 system_snapshots

**Objetivo**  
Persistir snapshots de contexto sistêmico por rodada.

**Owner primário**  
Diretor de QA, Replay e Validação

---

## 2.46 component_catalog

**Objetivo**  
Catalogar componentes do sistema.

**Owner primário**  
Diretor de Processos, Produto e Documentação Técnica

---

## 2.47 governance_decisions

**Objetivo**  
Persistir decisões do conselho e aprovações formais.

**Owner primário**  
Presidente do Conselho

---

## 2.48 system_changes_log

**Objetivo**  
Persistir log de mudança de sistema.

**Owner primário**  
Diretor de Segurança e Governança

---

## 2.49 architecture_decision_records

**Objetivo**  
Persistir decisões arquiteturais formais.

**Owner primário**  
Diretor de Arquitetura de Sistemas

---

## 2.50 test_suites

**Objetivo**  
Catalogar suites de teste.

**Owner primário**  
Diretor de QA, Replay e Validação

---

## 2.51 test_cases

**Objetivo**  
Catalogar casos de teste.

**Owner primário**  
Diretor de QA, Replay e Validação

---

## 2.52 test_runs

**Objetivo**  
Persistir execuções de suites.

**Owner primário**  
Diretor de QA, Replay e Validação

---

## 2.53 test_results

**Objetivo**  
Persistir resultados de testes.

**Owner primário**  
Diretor de QA, Replay e Validação

---

## 2.54 validation_reports

**Objetivo**  
Persistir relatórios consolidados de validação.

**Owner primário**  
Diretor de QA, Replay e Validação

---

## 2.55 golden_datasets

**Objetivo**  
Persistir datasets canônicos de regressão.

**Owner primário**  
Diretor de Engenharia Quantitativa

---

## 2.56 golden_scenarios

**Objetivo**  
Persistir cenários canônicos esperados.

**Owner primário**  
Diretor de Engenharia Quantitativa

---

## 2.57 regression_baselines

**Objetivo**  
Persistir baselines de regressão por componente.

**Owner primário**  
Diretor de QA, Replay e Validação

---

## 2.58 component_health_checks

**Objetivo**  
Persistir estado de saúde por componente.

**Owner primário**  
Diretor de Infraestrutura, SRE e Operação

---

## 2.59 pipeline_health_checks

**Objetivo**  
Persistir saúde por pipeline.

**Owner primário**  
Diretor de Infraestrutura, SRE e Operação

---

## 2.60 data_quality_checks

**Objetivo**  
Persistir resultados de qualidade de dados.

**Owner primário**  
Diretor de Dados de Mercado

---

## 2.61 production_readiness_gates

**Objetivo**  
Persistir gates de prontidão para produção.

**Owner primário**  
Conselheiro de Produção e Resiliência

---

# 3. PRÓXIMOS ARTEFATOS IMEDIATOS

## Ordem oficial
1. Data Dictionary
2. Pipeline Catalog
3. Test Matrix
4. Production Readiness Checklist

## Justificativa
Esses 4 artefatos destravam:
- implementação do banco;
- detalhamento de pipelines;
- validação automatizada;
- promoção segura.

---

# 4. CRITÉRIO DE ACEITE DESTE DOCUMENTO

O Data Dictionary inicial é considerado aprovado se:
- cobrir as principais tabelas do blueprint;
- atribuir owner por tabela;
- esclarecer objetivo por tabela;
- reduzir ambiguidade para implementação;
- servir como base imediata do Pipeline Catalog e da Test Matrix.

---

# 6. EXTENSÕES ESTRUTURAIS OBRIGATÓRIAS DESTA VERSÃO

## 6.1 Control Plane & Change Management

### Tabela: change_requests
**Objetivo**  
Registrar propostas de mudança vindas do usuário, agentes ou diretoria.

**Campos sugeridos**
- id
- request_code
- requested_by
- request_type
- target_scope
- summary
- detail
- classification
- environment_target
- status
- created_at

**Por que existe**  
Sem ela, a mudança via mobile não tem trilha formal.

**Testes**
- request criada
- target_scope preenchido
- classificação presente

---

### Tabela: change_request_reviews
**Objetivo**  
Registrar pareceres formais da diretoria e agentes.

**Campos sugeridos**
- id
- change_request_id
- reviewer_role
- review_type
- recommendation
- notes
- created_at

**Por que existe**  
Para que a “conversa com a diretoria” vire governança real.

---

### Tabela: change_request_artifacts
**Objetivo**  
Ligar mudanças a artefatos, reports, diffs lógicos e evidências.

---

### Tabela: release_requests
**Objetivo**  
Registrar pedidos formais de promoção/publicação.

---

### Tabela: promotion_runs
**Objetivo**  
Registrar promoção entre homologação e produção.

---

### Tabela: rollback_events
**Objetivo**  
Registrar reversões.

---

### Tabela: approval_actions
**Objetivo**  
Registrar aprovações e rejeições do usuário, diretoria ou conselho.

---

## 6.2 Setup-as-Configuration e Report-as-Configuration

### Tabela: report_templates
**Objetivo**  
Catalogar templates de relatório.

### Tabela: report_template_versions
**Objetivo**  
Versionar templates de relatório.

### Tabela: setup_template_versions
**Objetivo**  
Preparar formalmente o uso de setup como configuração versionável.

### Tabela: setup_distribution_catalog
**Objetivo**  
Separar setup interno de setup distribuível/comercializável.

---

## 6.3 Environments

### Tabela: environments
**Objetivo**  
Catalogar ambientes (`hml`, `prod`, futuros).

### Tabela: environment_parameters
**Objetivo**  
Persistir parâmetros por ambiente.

### Tabela: environment_releases
**Objetivo**  
Registrar qual release está vigente por ambiente.

---

## 6.4 AI Orchestration & Model Governance

### Tabela: model_providers
**Objetivo**  
Catalogar modelos externos.

### Tabela: model_routing_policies
**Objetivo**  
Definir qual modelo usar em qual tarefa.

### Tabela: model_consensus_runs
**Objetivo**  
Registrar consenso entre modelos em tarefas críticas.

### Tabela: model_fallback_events
**Objetivo**  
Registrar fallback de modelo.

### Tabela: ai_usage_logs
**Objetivo**  
Registrar custo, uso e contexto de IA.

---

## 6.5 Ajustes de princípios no Data Dictionary

A partir desta versão, toda tabela crítica do IGTR deve responder:
- em qual ambiente atua;
- se impacta control plane;
- se impacta distribuição comercial;
- se pode ser alvo de mudança via mobile;
- se depende de IA externa;
- se precisa de aprovação para publish.
