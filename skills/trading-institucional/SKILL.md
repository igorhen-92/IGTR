---
name: trading-institucional
description: Valida lógicas de mercado (regimes, risco, slippage, runner).
---

## 1. Objetivo
Assegurar que as lógicas obedeçam à robustez institucional, banindo overfitting e setups frágeis.

## 2. Quando usar
Quando a lógica de um setup, filtro ou gate estiver sendo alterada.

## 3. Quando não usar
Para formatar JSON ou UI do painel Pine.

## 4. Entradas esperadas
Lógica do Setup/Filtro e seus testes.

## 5. Saídas obrigatórias
Aprovação ou veto quantitativo.

## 6. Workflow obrigatório
1. Validar adequação a regime.
2. Validar punição por slippage e custo.
3. Checar amostra mínima (Day Trade vs Swing).
4. Validar tese de saída (Runner, Pyramiding).

## 7. Checklist de validação
- [ ] Existe validação de liquidez?
- [ ] A melhoria não é meramente cosmética?
- [ ] O risco é normalizado?

## 8. Critérios de aceite
Veto absoluto a melhorias cosméticas que piorem robustez out-of-sample.

## 9. Relação com outras skills
Dita regras para o `pinescript-governado` implementar.

## 10. Conflitos e precedência
Nível 9.

## 11. Exemplos curtos de uso
Se um ADD pyramiding não tiver proteção prévia, é reprovado.

## 12. Status possíveis
`APPROVED`, `NEEDS_FIX`.

## 13. Regra de Não Acionamento
- Esta skill não deve ser usada fora dos gatilhos definidos.
- Se acionada fora de escopo, deve registrar `NOT_APPLICABLE` e não interferir.
- Skills temáticas não podem criar obrigação fora do tema.
- Skills satélites não podem sobrescrever skills core.
