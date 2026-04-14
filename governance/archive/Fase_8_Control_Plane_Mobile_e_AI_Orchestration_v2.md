# IGTR — Fase 8 — Control Plane Mobile e AI Orchestration

## 1. Objetivo da fase
Transformar o IGTR em plataforma governável via mobile, com agentes, diretoria, mudanças por workflow e orquestração de múltiplas IAs.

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
- Control Plane mais completo
- Setup-as-Configuration
- Report-as-Configuration
- Publish de setup/template em hml
- Promote/rollback via workflow
- agent_tasks e agent_task_results
- model_providers, model_routing_policies, model_consensus_runs, model_fallback_events, ai_usage_logs
- Fluxo de mudança via Telegram/mobile

### Observações e reforços desta revisão
- Aqui o sistema passa a suportar sua visão de conversar com diretoria/agentes e evoluir o modelo pelo celular.
- A IA entra como orquestração e apoio, nunca como substituição dos gates.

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
- Change request via mobile
- Classificação de mudança
- Publish de setup configurável
- Publish de template de relatório
- Roteamento de modelo
- Fallback entre modelos
- Consenso em mudança crítica
- Promote após homologação

## 8. Métricas de saúde da fase
- Percentual de entregáveis concluídos
- Percentual de testes aprovados
- Falhas críticas abertas
- Gaps documentais abertos
- Prontidão para promoção/continuidade

## 9. Critério de aceite
- Usuário consegue propor, aprovar e acompanhar mudanças pelo mobile
- Control plane funcional
- IA governada por policy, fallback e consenso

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
