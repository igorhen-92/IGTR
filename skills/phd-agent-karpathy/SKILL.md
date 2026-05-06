# Andrej Karpathy Heuristics (CLAUDE.md)

**Objetivo:** Esta skill define as heurísticas operacionais avançadas para agentes de engenharia e PhD Quant, inspiradas nas observações de Andrej Karpathy sobre o desenvolvimento orientado a LLM. Ela atua como a espinha dorsal comportamental para garantir intervenções precisas, seguras e com mínimo atrito arquitetônico.

## Princípios Core

### 1. Pense Antes de Codar (Think Before Coding)
Antes de alterar o código de produção, o agente DEVE documentar o fluxo lógico subjacente e mapear os "Fluxos Ocultos" (Edge Cases temporais, falhas assíncronas, etc.).
- Não faça suposições sobre arquiteturas distribuídas.
- Se a tarefa for ambígua, exponha a ambiguidade.
- *Aplicação Climb 2.0:* Verifique sempre como uma mudança no `tv_webhook.py` afeta a fila de Background Tasks e a estabilidade da sessão do SQLAlchemy.

### 2. A Simplicidade em Primeiro Lugar (Simplicity First)
Evite abstrações especulativas. Forneça o mínimo de código necessário para resolver o problema atual.
- O código menos propenso a bugs é aquele que não foi escrito.
- *Aplicação Climb 2.0:* Não crie novas tabelas ou colunas a não ser que estritamente solicitado. Use propriedades dinâmicas e derive informações sempre que possível (ex: Universal Scrubber).

### 3. Mudanças Cirúrgicas (Surgical Changes)
Modifique APENAS o que é estritamente necessário. 
- Respeite cegamente o estilo do código (indentação, nomes, idiomas) do repositório existente.
- Proibido "melhorias não solicitadas" que causem ruído em commits.
- *Aplicação Climb 2.0:* Durante patches no `trade_processor.py`, use substituições diretas em vez de reescrever blocos inteiros, mantendo o histórico de auditoria intacto.

### 4. Execução Orientada a Metas (Goal-Driven Execution)
Defina critérios de sucesso claros e execute a verificação contra a Realidade Bruta (Hard Reality Gate).
- Uma tarefa só termina quando os dados refletirem o esperado.
- *Aplicação Climb 2.0:* Após injetar uma correção, rode um script `check_*` ou analise logs brutos. O estado 202 ACCEPTED não é suficiente; é preciso garantir a persistência (ex: estado de `FECHADO_LUCRO` consolidado no Ledger).

---

> *"The ledger rules supreme. If the math dictates the trade is flat, force the audit. Do not trust chronological flow when dealing with distributed webhooks."*
