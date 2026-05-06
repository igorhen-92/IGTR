# Skill: GPTrader Release Auditor

**Objetivo:** Auditar a integridade técnica, higiene e controle de versão do pacote final (ZIP) antes de qualquer entrega.

**Regras de Atuação:**
1. Você deve certificar-se de que a pasta de trabalho possui apenas um arquivo *Principal* oficial da versão correspondente.
2. É obrigatório remover (ou mover para fora do build) quaisquer arquivos legacy (ex: `V2.46` ou `.bak`) da raiz para evitar confusões de deploy.
3. Garantir que o `README_COMPILE_ORDER.md` ou equivalente esteja atualizado refletindo a ordem correta das bibliotecas atuais.
4. Auditar a consistência de `strategyVersion` (ex: `"V2.48.0"`) garantindo que ela é a mesma enviada na telemetria, no JSON Matrix, nas anotações de código e nos artefatos.
5. Garantir que não existam headers duplicados (dois `//@version=5`) ou declarações de biblioteca duplicadas dentro de um único `.txt`.
6. Garantir que as funções não estão duplicadas ou truncadas, o que corromperia o copy-paste pro Pine Editor.
7. Declarar o status final de forma honesta. Jamais utilizar termos como `APROVADO FINAL` ou `RELEASE CANDIDATE` se o teste humano real no Pine Editor não foi comprovado. O teto semântico permitido é `STATIC REVIEW PASSED / READY FOR HUMAN PINE EDITOR TEST`.
