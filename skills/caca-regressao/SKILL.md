---
name: caca-regressao
description: Investiga se uma nova entrega quebrou um requisito anterior aprovado.
---

## 1. Objetivo
Proteger o histórico do sistema (não retroceder).

## 2. Quando usar
Sempre que uma refatoração massiva ocorrer.

## 3. Quando não usar
Na criação inicial de um arquivo.

## 4. Entradas esperadas
Versão anterior vs atual e diffs.

## 5. Saídas obrigatórias
Alerta de regressão e recomendação de rollback.

## 6. Workflow obrigatório
1. Extrair diff.
2. Comparar com requisitos anteriores.
3. Apontar quebra.

## 7. Checklist de validação
- [ ] A nova versão preserva a antiga funcionalidade vital?

## 8. Critérios de aceite
Impedir avanço se houver quebra silenciosa.

## 9. Relação com outras skills
Suporte a `auditoria-de-entrega`.

## 10. Conflitos e precedência
Nível 12.

## 11. Exemplos curtos de uso
Avisa se o fix de PnL quebrou o cálculo do Mirror-15 que funcionava.

## 12. Status possíveis
`APPROVED`, `BLOCKED`.

## 13. Regra de Não Acionamento
- Esta skill não deve ser usada fora dos gatilhos definidos.
- Se acionada fora de escopo, deve registrar `NOT_APPLICABLE` e não interferir.
- Skills temáticas não podem criar obrigação fora do tema.
- Skills satélites não podem sobrescrever skills core.
