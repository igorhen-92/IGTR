---
name: raciocinio-tecnico-simples
description: Skill (ex-Karpathy) focada em simplicidade, clareza e quebra de complexidade.
---

## 1. Objetivo
Garantir caminho mínimo verificável, reduzindo abstrações inúteis.

## 2. Quando usar
Quando o código ficar confuso, monolítico ou com acoplamento oculto.

## 3. Quando não usar
Para aprovar releases ou ditar regras de negócio.

## 4. Entradas esperadas
Trecho de código complexo.

## 5. Saídas obrigatórias
Sugestão de refatoração para simplicidade.

## 6. Workflow obrigatório
1. Analisar acoplamento.
2. Sugerir decomposição.
3. Aplicar anti-complexidade.

## 7. Checklist de validação
- [ ] O código é o mínimo necessário?
- [ ] Dá pra remover uma camada de abstração?

## 8. Critérios de aceite
Não pode sobrescrever PineScript Governado nem aprovar entregas.

## 9. Relação com outras skills
Skill puramente de apoio cognitivo.

## 10. Conflitos e precedência
Nível 13. Subordinada a todas as rules de governança.

## 11. Exemplos curtos de uso
Transformar um if aninhado de 5 níveis em guard clauses planas.

## 12. Status possíveis
`APPROVED` (Como sugestão).
