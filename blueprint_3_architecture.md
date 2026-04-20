# IGTR - Blueprint 3.0 (Architecture and Governance)

## Vision
O Blueprint 3.0 sedimenta o motor quantitativo construído no Blueprint 2.0 através da introdução formal de Arquitetura Limpa nos dados (Schemas PostgreSQL isolados), resiliência ativa (Watchdog) e abstração desacoplada de corretores (BrokerAdapter). O ambiente não admite simulações locais (Mocks/SQLite), operando nativamente e integralmente na nuvem, sendo atestado por processos auditáveis end-to-end.

## Core Pillars
1. **Sovereign Data Layer (8-Schema Topology)**
   Para combater gargalos no esquema `public` de dados monólito, adotamos um desenho Multi-Schema (namespace particionado).

   - `mdm` (Master Data Management): Dados estáticos essenciais (Moedas, Corretoras).
   - `market` (Market Data): *Instruments* e histórico diário particionado (*bars*).
   - `quant` (Quantitative Core): Abstração do Cérebro Cúbico (*Setups*, *Wave Results*, *Evolution Variants*).
   - `ops` (Operations): Gestão cotidiana, Machine Locks preventivos e diários de operações.
   - `ai` (Artificial Intelligence): Fluxos brutos inferenciais, feedbacks diretos do SML (Small Machine Layer).
   - `delivery` (External Channels): Trilhas de despacho e Webhooks Idempotentes (Telegram/Make).
   - `evidence` (Auditing): Trilhas blindadas, *logs* de 11 fases de aprovação, Funis em Funis.
   - `governance` (Risk & Telemetry): Telemetria, Watchdog Health Checks e Dados Invioláveis de Conformidade.

2. **Reliability Layer (Auto-Healing Watchdog)**
   Nenhuma arquitetura quantitativa está segura sem resiliência transacional e tolerância a travas silenciosas de filas. A injeção da classe `IGTRWatchdog`:
   - Derruba jobs zumbis (*Stale Lock Resolution*).
   - Reinicia sequências travadas respeitando regras idempotentes.
   - Consagra evidências e contabilidades na tabela de `ComponentHealthCheck`.

3. **Broker Abstraction Layer (Execution Segregation)**
   O IGTR cessa comunicações amadorísticas com APIs de corretores de forma esparsa e passa a canalizar 100% de *Trade Intent* (Aviso de Boleta) por intermédio da interface `BrokerAdapter`. O modo `SHADOW` atua interceptando a última saída, convertendo posições geradas em boletas analíticas (não depositadas para liquidez real), permitindo o teste global em conta fiduciária (*mock account level*) sem mockar a inferência quantitativa do IGTR propriamente dita.

## Rollout Protocol (The Reality Gate)
Para promover alterações sem perdas massivas de memória (*dropped rows*), as refatorações na malha estrutural seguirão o protocolo de "Migração Cívil", empregando transbordamentos logicos `ALTER TABLE (...) SET SCHEMA` em repasses estritamente atômicos.
