# ADR 0001: Schema Partitioning and Reliability Layer (Blueprint 3.0)

## Status
Accepted

## Context
A plataforma IGTR evoluiu a partir da abstração SQLite para uma fundação PostgreSQL totalmente hospedada em nuvem. Com o sucesso da certificação "Hard Reality Gate", atestando a performance das Fases Cúbicas de Evolução, tornou-se obrigatória a separação dos dados lógicos para prevenir contenções operacionais e facilitar políticas granulares de concessão de acesso e backup em ambientes *Always-On*. Além disso, a arquitetura até então dependia de processamentos manuais sem mecanismos adequados para resgatar instâncias em lock e falhas downstream.

## Decision
Para estruturar e fundar o nível de **Blueprint 3.0**, tomamos a decisão formal de:

1. **Schema Partitioning Obrigatório**: Todo o banco Postgres passará por migração "não-destrutiva" (DDL `ALTER TABLE SET SCHEMA`), sendo encapsulado nos seguintes esquemas (em contraste com o *public*):
    * `mdm` e `market`: Referências dos ativos e *market bars*.
    * `quant`: Gestão dos setups teóricos e *evolution_variants* geradas via ML/LLM.
    * `ops`: Operacional tático diário (*daily_operational_decisions*, *locks*, *decision_records*).
    * `evidence`: Pistas de auditoria cristalinas (*blueprint_audit_trail*, *dplus1_reviews*).
    * `delivery`: Mensageria síncrona/idempotente via *Make / Telegram*.
    * `governance`: Snapshots de sistema, *lineage* de dados e painel de validação de *watchdog*.

2. **Reliability Layer (Watchdog)**: Implementaremos o `IGTRWatchdog`, uma classe isolada cuja responsabilidade primária é a cura (Auto-Healing) das tabelas transacionais, destravando *PipelineExecutionLocks* abandonados ou reconectando componentes falhos.

3. **Broker Abstraction Layer**: Todos os envios finais sairão progressivamente das amarras internas para um modelo "Adapter-Centric" através do `BrokerAdapter`, padronizando o modo de execução como `SHADOW` para monitoramento isento de risco financeiro.

## Consequences
- O ORM global (SQLALchemy) passará a forçar declarações explícitas de `schema=...` em todos os seus modelos.
- Dependências analíticas externas (e.g. Supabase, PowerBI) deverão ser remapeadas, pois as tabelas deixarão de residir no escopo global.
- Toda modificação estrutural na nuvem não implicará *drop* dos dados consolidados, mantendo nossa história quantitativa íntegra.
