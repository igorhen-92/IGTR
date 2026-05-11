---
name: construtor-de-prompt
description: Gera prompts fechados baseados em requisitos para a IA executar em fases pequenas.
---

## 1. Objetivo
Fragmentar tarefas complexas em prompts estanques, exigindo validação cruzada.

## 2. Quando usar
Após a extração de requisitos, antes de começar a codificar.

## 3. Quando não usar
Na etapa de auditoria de evidência.

## 4. Entradas esperadas
REQ-IDs e o plano de implementação.

## 5. Saídas obrigatórias
Escopo fechado com Definition of Done (DoD).

## 6. Workflow obrigatório
1. Definir Fases.
2. Aplicar ciclo: DESENVOLVER -> VALIDAR -> CORRIGIR -> VALIDAR -> EVIDÊNCIA.

## 7. Checklist de validação
- [ ] O escopo está fechado?
- [ ] Proibiu mock e placeholders?

## 8. Critérios de aceite
Validação real (diff/grep) é obrigatória. Validação narrativa é proibida.

## 9. Relação com outras skills
Depende do `livro-de-requisitos`. Sujeita à `auditoria-de-prompt`.

## 10. Conflitos e precedência
Nível 8.

## 11. Exemplos curtos de uso
Se falhar a primeira validação, não emite evidência final; entra em loop de correção.

## 12. Status possíveis
`APPROVED`, `NEEDS_FIX`.
