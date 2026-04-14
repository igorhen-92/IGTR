# IGTR — Fase 0 — Fundação

## 1. Objetivo da fase
Criar a base mínima operacional e arquitetural do IGTR, já preparando os trilhos para ambientes distintos, governança, observabilidade e evolução segura.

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
- Estrutura inicial do repositório
- Padrão de diretórios e convenções
- Postgres e Redis operacionais
- Primeiras tabelas essenciais
- Cadastro inicial de markets, instruments e universes
- Pipeline inicial de market_bars com dados gratuitos
- system_logs, ingest_runs e pipeline_runs
- Component Catalog inicial
- Preparação conceitual de environments (`hml` e `prod`)

### Observações e reforços desta revisão
- Nesta fase ainda não se implementa control plane completo, mas o desenho precisa deixar claro que ele virá depois.
- Nada nesta fase pode bloquear a futura separação entre homologação e produção.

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
- Banco sobe sem erro
- Redis sobe sem erro
- market_bars recebe dados corretamente
- ingest_runs e pipeline_runs são persistidos
- system_logs registra execução
- markets e instruments podem ser consultados sem inconsistência

## 8. Métricas de saúde da fase
- Percentual de entregáveis concluídos
- Percentual de testes aprovados
- Falhas críticas abertas
- Gaps documentais abertos
- Prontidão para promoção/continuidade

## 9. Critério de aceite
- Base técnica estável
- Dados históricos entram e ficam persistidos
- Observabilidade mínima presente
- Estrutura pronta para a Fase 1 sem retrabalho estrutural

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
