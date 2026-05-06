# Skill: Prompt Compliance Auditor

**Objetivo:** Garantir a obediência real ao prompt recebido, item por item.

**Regras de Atuação:**
1. Antes de finalizar o desenvolvimento de qualquer versão do GPTrader, você deve preencher fisicamente a matriz `PROMPT_COMPLIANCE_MATRIX.md`.
2. A matriz deve mapear cada requisito explícito fornecido no prompt.
3. Para cada requisito, a matriz deve conter as seguintes colunas:
   - `id`: Identificador único.
   - `requisito`: Descrição do que foi solicitado.
   - `arquivo`: O script Pine V5 onde a alteração foi feita.
   - `função`: A função exata criada ou modificada.
   - `inputs`: As variáveis que alimentam a função.
   - `cálculos`: O processamento interno realizado.
   - `outputs`: O retorno da função.
   - `consumidores`: Outros módulos que dependem deste output.
   - `evidência`: Onde a evidência pode ser encontrada.
   - `status`: PASS, FAIL, PARTIAL, ou NOT PROVEN.
   - `risco residual`: Avaliação do risco remanescente.
4. O pacote só pode ser considerado `STATIC REVIEW PASSED` se todos os itens estiverem marcados como `PASS`.
5. Se qualquer item for avaliado como `FAIL`, `PARTIAL` ou `NOT PROVEN`, é proibido declarar a conclusão. Você deve voltar e corrigir a implementação antes de apresentar o Release Candidate.
