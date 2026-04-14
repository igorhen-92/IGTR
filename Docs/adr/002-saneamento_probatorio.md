# ADR 002: Processo de Saneamento Probatório e Bloqueios Operacionais

## Status
Aprovado (Wave 3.5 Institucional)

## Contexto
O IGTR possui um fluxo de governança dividido em Waves. Durante a Wave 3.5, percebeu-se que o avanço a fases vindouras de Automação Reativa da Execução estava ocorrendo sob risco probabilístico e metadados verbais de sucesso. Isso viola os requerimentos de segurança da Seção 2 do Master Blueprint v5.

## Decisão
Foi instituído o "Saneamento Probatório" com Enforcements rígidos (Travas Gatekeepers). O sistema agora requer que antes de qualquer evolução de release, exista evidência física baseada em Logs reais no caminho principal (Root) gerado assincronamente por simulações Shadow em ambiente 100% igual ao de produção.
Quaisquer falhas na "Auditoria de Existência" por omissão de script causam o bloqueio imediato do pipeline (NO-GO).

## Impacto
- **Positivo**: Erradicação da chance do projeto evoluir fundado em suposições (Mocks).
- **Negativo**: Rigidez temporal maior no ciclo de vida de lançamentos (Time To Market reduzido).
- **Owner**: Diretoria de Qualidade, Replay e Validação (Camada QA).
