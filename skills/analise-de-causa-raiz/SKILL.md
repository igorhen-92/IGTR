---
name: analise-de-causa-raiz
description: Vai a fundo nos problemas intermitentes (crashing loops, null pointers).
---

## 1. Objetivo
Parar de consertar os sintomas e corrigir o sistema estruturalmente.

## 2. Quando usar
Quando o Pine v5 lançar RuntimeError repetido ou timeouts.

## 3. Quando não usar
Para linting simples.

## 4. Entradas esperadas
StackTrace ou erro do compilador Pine.

## 5. Saídas obrigatórias
Hipótese de Causa Raiz e correção sistêmica.

## 6. Workflow obrigatório
1. Mapear sintoma -> Fato observado -> Hipótese -> Causa Provável -> Causa Raiz.
2. Propor prevenção.

## 7. Checklist de validação
- [ ] A correção abordou a causa raiz sistêmica e não apenas cosmética?

## 8. Critérios de aceite
Obrigatório focar no 'por que' antes de escrever o 'como'.

## 9. Relação com outras skills
Independente, age por demanda.

## 10. Conflitos e precedência
Nível 12.

## 11. Exemplos curtos de uso
Se array.get() estoura limite, investigar por que o índice passou e não apenas colocar 'if size > 0'.

## 12. Status possíveis
`APPROVED`.

## 13. Regra de Não Acionamento
- Esta skill não deve ser usada fora dos gatilhos definidos.
- Se acionada fora de escopo, deve registrar `NOT_APPLICABLE` e não interferir.
- Skills temáticas não podem criar obrigação fora do tema.
- Skills satélites não podem sobrescrever skills core.
