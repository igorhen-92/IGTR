---
name: revisao-de-arquitetura
description: Mantém o DAG (Grafo Direcionado Acíclico) das libs Pine e as fronteiras arquiteturais.
---

## 1. Objetivo
Evitar circular imports e contaminação de dependências.

## 2. Quando usar
Ao criar ou modificar importações de bibliotecas.

## 3. Quando não usar
Para correções de pequenos bugs lógicos.

## 4. Entradas esperadas
Aviso de alteração estrutural no Principal.

## 5. Saídas obrigatórias
Alerta de violação de fronteira.

## 6. Workflow obrigatório
1. Revisar DAG.
2. Checar fronteira Principal/libs.
3. Checar responsabilidade única.

## 7. Checklist de validação
- [ ] As libs se mantêm puras?
- [ ] A execução está concentrada no Principal?

## 8. Critérios de aceite
Deve barrar circular dependencies em PineScript.

## 9. Relação com outras skills
Apoio a `pinescript-governado`.

## 10. Conflitos e precedência
Nível 12.

## 11. Exemplos curtos de uso
Impede a importação de `SaidasProV2` dentro de `EntradaProV2` se gerar ciclo.

## 12. Status possíveis
`APPROVED`, `NEEDS_FIX`.

## 13. Regra de Não Acionamento
- Esta skill não deve ser usada fora dos gatilhos definidos.
- Se acionada fora de escopo, deve registrar `NOT_APPLICABLE` e não interferir.
- Skills temáticas não podem criar obrigação fora do tema.
- Skills satélites não podem sobrescrever skills core.
