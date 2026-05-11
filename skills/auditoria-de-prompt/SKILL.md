---
name: auditoria-de-prompt
description: Revisa e bloqueia prompts mal formados antes da execução (pré-execução).
---

## 1. Objetivo
Atuar como firewall contra alucinação ou tarefas ambíguas.

## 2. Quando usar
Antes de iniciar qualquer edição de código (antes do desenvolvedor atuar).

## 3. Quando não usar
Após o código já ter sido entregue.

## 4. Entradas esperadas
O plano do prompt/tarefa construído.

## 5. Saídas obrigatórias
Veredito `APPROVED` ou bloqueio com motivo.

## 6. Workflow obrigatório
1. Checar escopo fechado.
2. Checar REQ-IDs.
3. Checar TASK atualizada.
4. Checar Definition of Done e regra anti-falso-DONE.

## 7. Checklist de validação
- [ ] Tem regra anti-falso-DONE?
- [ ] Exige validação real?
- [ ] Há arquivos obrigatórios no escopo?

## 8. Critérios de aceite
Deve bloquear se a tarefa pedir 'faça X' sem definir 'como validar X'.

## 9. Relação com outras skills
Audita a saída do `construtor-de-prompt`.

## 10. Conflitos e precedência
Nível 9.

## 11. Exemplos curtos de uso
Se o prompt diz 'verificar se funciona', auditoria bloqueia exigindo 'rodar grep no arquivo e verificar a saída X'.

## 12. Status possíveis
`APPROVED`, `BLOCKED`.
