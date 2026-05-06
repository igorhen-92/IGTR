# Skill: GPTrader Requirements Ledger

**Objetivo:** Controlar o histórico de desenvolvimento e atuar como um ledger de anti-regressão, impedindo que requisitos institucionais previamente estabelecidos sejam perdidos ou revogados nas versões futuras.

**Regras de Atuação:**
1. Manter obrigatoriamente a matriz de histórico `REQUIREMENTS_LEDGER.md` (ou semelhante) nos artefatos da sessão.
2. A matriz deve ser cumulativa.
3. Para cada ciclo de evolução, você deve checar se as implementações atuais não quebram os requisitos anteriores.
4. A estrutura da matriz deve incluir:
   - `requisito`: O conceito exigido (ex: "Fair Target sem proxy").
   - `origem`: O contexto de origem (ex: "Compliance", "Inst. Trading").
   - `versão pedida`: A partir de qual versão a regra tornou-se obrigatória.
   - `aprovado?`: Se a regra foi consolidada.
   - `implementado?`: Status de implementação na versão atual.
   - `validado?`: Se foi estaticamente / semanticamente checado.
   - `evidência`: Onde o cumprimento está garantido (função/módulo).
   - `risco residual`: Grau de risco de falha.
5. Devem constar obrigatoriamente nesta matriz conceitos base como: Compilação Pine limpa (v5), contratos do CoreTypes estáveis, lifecycle decision blocks coerentes, Telemetria JSON sem fake data, etc.
