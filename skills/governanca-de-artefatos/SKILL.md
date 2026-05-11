---
name: governanca-de-artefatos
description: Controla a manutenção e rastreabilidade dos arquivos vivos e históricos do projeto (/project-governance).
---

## 1. Objetivo
Impedir que pendências sumam e que o estado do projeto se perca. Manter a integridade da `TASK.md` e do `BASE_CONHECIMENTO.md`.

## 2. Quando usar
No início e no fim de qualquer prompt para registrar o estado e migrar históricos.

## 3. Quando não usar
Para validar lógica de trading ou auditar a qualidade do PineScript.

## 4. Entradas esperadas
Arquivos da pasta `/project-governance/`.

## 5. Saídas obrigatórias
Arquivos Markdown atualizados com o status das tarefas.

## 6. Workflow obrigatório
1. Ler `TASK.md` atual.
2. Identificar pendências e classificar (CARRY_FORWARD, IMPLEMENTED, etc).
3. Atualizar históricos.
4. Atualizar arquivos vivos.

## 7. Checklist de validação
- [ ] `TASK.md` é atualizado durante a execução?
- [ ] Pendências antigas têm destinação rastreável?
- [ ] Históricos foram apensados?

## 8. Critérios de aceite
Nenhum item pendente pode desaparecer sem justificativa formal.

## 9. Relação com outras skills
Subordinada ao `governanca-maestro`.

## 10. Conflitos e precedência
Nível 6. Acima das skills de auditoria técnica.

## 11. Exemplos curtos de uso
Ao fim do prompt, move as tarefas concluídas de `TASK.md` para `HISTORICO_TASK.md`.

## 12. Status possíveis
`APPROVED`, `NEEDS_FIX`, `BLOCKED`.
