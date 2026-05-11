---
name: revisao-de-codigo-senior
description: Peer Review adicional focada em escalabilidade técnica e padrões.
---

## 1. Objetivo
Garantir a segunda opinião técnica sem suprimir a governança oficial.

## 2. Quando usar
Em componentes complexos como GatePack e Avaliador.

## 3. Quando não usar
Em componentes rasos (CoreTypes).

## 4. Entradas esperadas
Código final do desenvolvedor.

## 5. Saídas obrigatórias
Sugestão de refatoração avançada.

## 6. Workflow obrigatório
1. Analisar por falhas de borda (edge cases).

## 7. Checklist de validação
- [ ] O código é escalável?

## 8. Critérios de aceite
Não substitui `pinescript-governado` e não aprova release sozinha.

## 9. Relação com outras skills
Apoio a `pinescript-governado`.

## 10. Conflitos e precedência
Nível 12.

## 11. Exemplos curtos de uso
Sugerir a troca de loops O(n) por caches O(1).

## 12. Status possíveis
`APPROVED`, `NEEDS_FIX`.

## 13. Regra de Não Acionamento
- Esta skill não deve ser usada fora dos gatilhos definidos.
- Se acionada fora de escopo, deve registrar `NOT_APPLICABLE` e não interferir.
- Skills temáticas não podem criar obrigação fora do tema.
- Skills satélites não podem sobrescrever skills core.
