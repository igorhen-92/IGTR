---
name: livro-de-requisitos
description: Transforma todo pedido e correção em REQ-ID rastreável.
---

## 1. Objetivo
Garantir que não exista desenvolvimento sem um requisito base e sem um `PROMPT-ID` associado.

## 2. Quando usar
Assim que o usuário solicita uma alteração, nova funcionalidade ou correção de bug.

## 3. Quando não usar
Para escrever a solução técnica.

## 4. Entradas esperadas
Mensagem do usuário e/ou log de erro.

## 5. Saídas obrigatórias
Criação de `REQ-ID` com campos: fonte, descrição, status, PROMPT-ID, arquivo, critérios de aceite, evidência, risco.

## 6. Workflow obrigatório
1. Extrair requisitos do prompt.
2. Gerar `REQ-ID`.
3. Vincular a arquivos afetados.

## 7. Checklist de validação
- [ ] Todo pedido virou um `REQ-ID`?
- [ ] Existe vínculo com o `PROMPT-ID`?

## 8. Critérios de aceite
Nenhum requisito pode existir sem prompt e sem critério de aceite claro.

## 9. Relação com outras skills
Alimenta o `construtor-de-prompt`.

## 10. Conflitos e precedência
Nível 7.

## 11. Exemplos curtos de uso
`REQ-101`: Implementar Mirror-15 PnL | Prompt: `P-44` | Status: `PENDING`.

## 12. Status possíveis
`APPROVED`, `NEEDS_FIX`.
