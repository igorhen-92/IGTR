# IGTR — Fase 3 — Setup e Decision Engine

## 1. Objetivo da fase
Consolidar radares em setups formais, gerar decisões operacionais, ranking e trade box, já preparando o caminho para setup-as-configuration.

## 2. Relação com o Master Blueprint
Esta fase executa diretamente o que foi definido no Master Blueprint do IGTR.
Ela mantém coerência com:
- Core Engine
- Control Plane
- AI Orchestration Layer
- Ambientes `hml` e `prod`
- Governança e readiness para produção

## 3. Escopo da fase
### Entregáveis obrigatórios
- setups e setup_versions
- setup_radar_bindings
- execution_configs
- decision_runs, decisions, ranking_snapshots, non_trade_rankings, asset_states
- IGTR_SWING_CORE v0.0.1 operacional
- Trade box inicial

### Observações e reforços desta revisão
- Os setups devem nascer já como entidades configuráveis e versionadas.
- A modelagem deve preparar publish de setup em homologação e produção futuramente.

## 4. Dependências de entrada
- Master Blueprint vigente
- Data Dictionary vigente
- Pipeline Catalog vigente
- Test Matrix vigente
- Production Readiness Checklist vigente
- Aprovação do conselho para início da fase
- Owners mínimos identificados

## 5. O que deve ser feito
1. Refinar o escopo técnico da fase
2. Traduzir a fase em backlog executável
3. Implementar componentes previstos
4. Registrar mudanças em change log / ADR quando necessário
5. Executar testes obrigatórios
6. Emitir validation report
7. Avaliar readiness para a fase seguinte

## 6. Como esta fase será desenvolvida
- Implementação incremental
- Commits pequenos e verificáveis
- IA como apoio, nunca como substituição de gates
- Toda mudança crítica com trilha de aprovação
- Toda mudança relevante com documentação mínima atualizada

## 7. Como esta fase será testada
- Score final coerente
- Classificação correta
- Ranking ordenado
- Trade box consistente
- Replay básico por setup_version

## 8. Métricas de saúde da fase
- Percentual de entregáveis concluídos
- Percentual de testes aprovados
- Falhas críticas abertas
- Gaps documentais abertos
- Prontidão para promoção/continuidade

## 9. Critério de aceite
- Sistema gera decisões utilizáveis
- Ranking e não-operar funcionam
- Setups prontos para futura governança via control plane

## 10. Critério de bloqueio
A fase deve ser bloqueada se houver:
- falha crítica sem owner
- teste crítico reprovado
- health check crítico reprovado
- artefato obrigatório ausente
- contradição com o Master Blueprint
- risco operacional não tratado

## 11. Critério de promoção
A fase só é considerada encerrada quando:
- entregáveis obrigatórios estiverem concluídos
- testes críticos estiverem aprovados
- documentação mínima estiver atualizada
- validation report estiver emitido
- owner aprovador e conselho não tiverem veto aberto

## 12. Uso com Antigravity
Este PRD pode ser usado como documento executável para o Antigravity, desde que:
- seja acompanhado do Master Blueprint e artefatos derivados vigentes
- respeite homologação e produção como ambientes distintos
- não seja usado para promover mudanças sem gates do projeto
