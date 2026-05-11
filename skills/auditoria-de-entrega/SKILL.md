---
name: auditoria-de-entrega
description: Audita a saída final da execução (pós-execução) baseada em evidência.
---

## 1. Objetivo
Garantir que a entrega condiz com o pedido, reprovando evidências narrativas ('sucesso!').

## 2. Quando usar
Após a fase de execução, antes de declarar o prompt concluído.

## 3. Quando não usar
Antes do código ter sido testado via validação real.

## 4. Entradas esperadas
Arquivos alterados, TASK.md, e a Evidência Gerada.

## 5. Saídas obrigatórias
Status FINAL da etapa.

## 6. Workflow obrigatório
1. Comparar entrega contra TASK.md.
2. Comparar contra Livro de Requisitos.
3. Detectar regressões evidentes.
4. Auditar a `EVIDENCIA_<ID>.md` por provas (diff, grep).

## 7. Checklist de validação
- [ ] O retorno condiz com a Task?
- [ ] As provas na evidência são reais (grep, output) e não narrativa vazia?

## 8. Critérios de aceite
Deve reprovar e devolver para CORREÇÃO se a evidência não contiver prova tangível.

## 9. Relação com outras skills
Audita o final do ciclo orquestrado por `governanca-maestro`.

## 10. Conflitos e precedência
Nível 11.

## 11. Exemplos curtos de uso
Devolve erro se o desenvolvedor disser 'Atualizei a lib' sem mostrar o output do diff.

## 12. Status possíveis
`APPROVED`, `NEEDS_FIX`.
