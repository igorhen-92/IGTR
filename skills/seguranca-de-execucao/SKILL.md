---
name: seguranca-de-execucao
description: Auditoria de vazamento de credenciais e payload.
---

## 1. Objetivo
Blindar segredos e logs.

## 2. Quando usar
Antes de expor payloads de webhook JSON e exportação a Logs/MD.

## 3. Quando não usar
Em scripts internos do Pine que não se comunicam fora.

## 4. Entradas esperadas
Logs, Payloads, Evidências Markdown.

## 5. Saídas obrigatórias
Censura ou bloqueio de artefato.

## 6. Workflow obrigatório
1. Escanear por tokens e URLs sensíveis no payload.
2. Garantir censura (.env).

## 7. Checklist de validação
- [ ] Há credenciais hardcoded?
- [ ] A evidência vazou URL do webhook Render?

## 8. Critérios de aceite
Bloqueio imediato se houver credencial.

## 9. Relação com outras skills
Age como filtro de saída antes de qualquer gravação final em Markdown.

## 10. Conflitos e precedência
Nível 12.

## 11. Exemplos curtos de uso
Remove o token `x-api-key` das evidências postadas em Markdown.

## 12. Status possíveis
`APPROVED`, `BLOCKED`.

## 13. Regra de Não Acionamento
- Esta skill não deve ser usada fora dos gatilhos definidos.
- Se acionada fora de escopo, deve registrar `NOT_APPLICABLE` e não interferir.
- Skills temáticas não podem criar obrigação fora do tema.
- Skills satélites não podem sobrescrever skills core.
