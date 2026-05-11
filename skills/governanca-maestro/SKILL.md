---
name: governanca-maestro
description: Orquestra todas as skills, define a ordem de execução e impede o avanço sem evidência real.
---

## 1. Objetivo
Garantir que o ciclo de desenvolvimento siga estritamente o fluxo aprovado e resolver conflitos entre as demais skills.

## 2. Quando usar
Sempre que um prompt for iniciado ou quando houver divergência entre skills.

## 3. Quando não usar
Para analisar código PineScript ou ditar regras de trading.

## 4. Entradas esperadas
O prompt inicial do usuário e o estado atual da `TASK.md`.

## 5. Saídas obrigatórias
Diretrizes de execução, bloqueios e status final do prompt.

## 6. Workflow obrigatório
1. Invocar Governança de Artefatos.
2. Acionar Livro de Requisitos.
3. Acionar Construtor/Auditoria de Prompt.
4. Executar via PineScript Governado.
5. Acionar Auditoria de Entrega.
6. Atualização Histórica.

## 7. Checklist de validação
- [ ] A ordem de execução foi respeitada?
- [ ] Evidências reais foram cobradas?
- [ ] Nenhuma pendência da TASK foi esquecida?

## 8. Critérios de aceite
O prompt só avança se o workflow for validado. Status APPROVED exige todas as dependências saciadas.

## 9. Relação com outras skills
Controla todas as skills. Aciona `auditoria-de-entrega` no final.

## 10. Conflitos e precedência
Nível 5 na cadeia de comando. Acima de PineScript Governado.

## 11. Exemplos curtos de uso
Se `auditoria-de-prompt` falhar, Maestro bloqueia a execução.

## 12. Status possíveis
`APPROVED`, `NEEDS_FIX`, `BLOCKED`.

## 13. Orquestração por gatilho
Antes de qualquer execução, classificar o prompt e registrar em TASK.md:
- skills obrigatórias acionadas;
- skills temáticas acionadas;
- skills não acionadas;
- justificativa objetiva;
- riscos de omissão.
