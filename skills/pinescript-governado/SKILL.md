---
name: pinescript-governado
description: Dita regras estritas de linting, arquitetura e proibições no código PineScript.
---

## 1. Objetivo
Manter a base PineScript limpa, livre de v6, sem state mutations ocultas e alinhada ao Mirror-15.

## 2. Quando usar
Sempre que arquivos `.txt` de PineScript forem criados, lidos ou alterados.

## 3. Quando não usar
Em scripts Python soltos ou arquivos Markdown.

## 4. Entradas esperadas
Código PineScript sendo desenvolvido.

## 5. Saídas obrigatórias
Aprovações e bloqueios de sintaxe e arquitetura.

## 6. Workflow obrigatório
1. Escanear uso de `Pine v6`.
2. Escanear `strategy.*` em bibliotecas (proibir).
3. Escanear `alert()` fora de ExecManager (proibir).
4. Validar limites de linhas (<2000).

## 7. Checklist de validação
- [ ] Usa apenas Pine v5?
- [ ] `strategy.entry` restrito ao Principal?
- [ ] Mirror-15 e JSON V2 implementados?
- [ ] signalCompact `E|m=` usado em comentários?
- [ ] `stop0` é imutável?

## 8. Critérios de aceite
Qualquer violação resulta em bloqueio (NEEDS_FIX). Nenhuma exceção para `strategy.*` em libs.

## 9. Relação com outras skills
Trabalha com `trading-institucional`.

## 10. Conflitos e precedência
Nível 8. Sobrescreve recomendações seniores se conflitarem com regras do GPTrader.

## 11. Exemplos curtos de uso
Rejeita tentativa de colocar `strategy.close` na biblioteca `SaidasProV2`.

## 12. Status possíveis
`APPROVED`, `NEEDS_FIX`, `BLOCKED`.

## 13. Regra de Não Acionamento
- Esta skill não deve ser usada fora dos gatilhos definidos.
- Se acionada fora de escopo, deve registrar `NOT_APPLICABLE` e não interferir.
- Skills temáticas não podem criar obrigação fora do tema.
- Skills satélites não podem sobrescrever skills core.
