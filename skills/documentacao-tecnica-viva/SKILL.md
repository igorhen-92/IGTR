---
name: documentacao-tecnica-viva
description: Garante a saúde e atualização paralela dos Readmes e Base de Conhecimento.
---

## 1. Objetivo
Prevenir documentação assíncrona e espúria.

## 2. Quando usar
Ao concluir alterações lógicas maiores.

## 3. Quando não usar
Durante debug rápido.

## 4. Entradas esperadas
Código aprovado.

## 5. Saídas obrigatórias
Atualização na `/project-governance/BASE_CONHECIMENTO.md`.

## 6. Workflow obrigatório
1. Verificar alterações de regras.
2. Escrever na Base de Conhecimento.
3. Impedir documentação paralela conflitante.

## 7. Checklist de validação
- [ ] A base de conhecimento reflete as proibições atuais?

## 8. Critérios de aceite
Toda regra global nova deve figurar na base viva.

## 9. Relação com outras skills
Apoia `governanca-de-artefatos`.

## 10. Conflitos e precedência
Nível 12.

## 11. Exemplos curtos de uso
Atualiza o `BASE_CONHECIMENTO.md` se uma nova função de Render for acoplada.

## 12. Status possíveis
`APPROVED`.

## 13. Regra de Não Acionamento
- Esta skill não deve ser usada fora dos gatilhos definidos.
- Se acionada fora de escopo, deve registrar `NOT_APPLICABLE` e não interferir.
- Skills temáticas não podem criar obrigação fora do tema.
- Skills satélites não podem sobrescrever skills core.
