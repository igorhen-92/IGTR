---
name: engenharia-de-qualidade
description: Valida se os critérios de aceite e a cobertura estão robustos.
---

## 1. Objetivo
Garantir QA estrito.

## 2. Quando usar
Durante a formulação e testes do plano.

## 3. Quando não usar
Na execução direta de código Pine.

## 4. Entradas esperadas
O plano e a evidência.

## 5. Saídas obrigatórias
Parecer de qualidade e cobertura.

## 6. Workflow obrigatório
1. Checar Critérios de Aceite.
2. Validar evidência cruzada.
3. Revisar ciclo desenvolver-validar.

## 7. Checklist de validação
- [ ] Todos os fluxos alternativos foram testados?

## 8. Critérios de aceite
Reprova evidências que não cobrem edge cases explícitos.

## 9. Relação com outras skills
Apoio à `auditoria-de-entrega`.

## 10. Conflitos e precedência
Nível 12.

## 11. Exemplos curtos de uso
O código lida corretamente quando o JSON payload vier vazio do TradingView?

## 12. Status possíveis
`APPROVED`, `NEEDS_FIX`.
