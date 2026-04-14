# IGTR — Fase 4 — Telegram e Operação Assistida

## 1. Objetivo da fase
Colocar o sistema na mão do operador via Telegram, tanto para consumo de decisões quanto para primeiros comandos de controle.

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
- Bot Telegram
- Relatórios periódicos
- Alertas básicos
- Comandos remotos iniciais
- report_snapshots, remote_commands, user_actions

### Observações e reforços desta revisão
- Telegram nesta fase é tanto canal de operação quanto embrião do future mobile control plane.
- Ainda não é o workflow completo de change management, mas já precisa preparar esse caminho.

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
- Payload consistente com decision
- Envio com sucesso
- Comando remoto persistido
- Fallback mínimo em falha
- Relatório refletindo ranking correto

## 8. Métricas de saúde da fase
- Percentual de entregáveis concluídos
- Percentual de testes aprovados
- Falhas críticas abertas
- Gaps documentais abertos
- Prontidão para promoção/continuidade

## 9. Critério de aceite
- Usuário consegue operar o dia a dia via Telegram
- Interações ficam registradas
- Base pronta para control plane mais rico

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
