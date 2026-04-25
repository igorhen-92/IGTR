# RELEASE AND MODULE ROLLOUT CONTRACT V1

**Objetivo:** Contratualizar o controle atômico e visual de releases para a plataforma IGTR. O Release não é "Big Bang". Ele processa-se **por Aba**, **por Endpoint** e **por Contrato**. 

## 1. Granularidade de Avanço
- **Por Aba:** "Setup Viewer" vai à Prod. O "Mesa de Evolução" fica em HML.
- **Por Endpoint:** A rota `/api/v4/products` recebe bump de versão para V5.
- **Por Módulo:** "Overfitting Lab" ganha simulação Risk of Ruin.

## 2. Modos do Ciclo de Vida do Codebase
As interfaces e rotas co-existem suportando flag de Status:
- `[DRAFT]`: Rascunhos operados pelos 30 agentes.
- `[EM_DESENVOLVIMENTO]`: Branch de feature não visível ao web front.
- `[EM_HML]`: Módulo ativo na Render via Porta/IP oculto ou rota "Canary".
- `[CANÁRIO]`: Endpoint rebe 10% da carga de métricas para validar tempo E2E.
- `[PROD]`: Endpoint Live Oficial (Default Route).
- `[FROZEN]`: Aba suspensa temporariamente do painel de navegação devido à instabilidade (Ex: Falha de D+1).
- `[ROLLED_BACK]`: Descartada explicitamente, e substituída instantaneamente pela Baseline Estável (Conforme Dashboard Baseline Contract V1).

## 3. Estrutura Visual Obrigatória no Cockpit
Nenhum painel entrará em Prod sem que as seguintes métricas estejam abertas numa nova interface Administrativa Executiva ("**Release Center**"):
1. **Baseline Estável Associada**: ID / Commit da view operante.
2. **Versão Candidata**: Nome do Merge/Branch atual e seu peso em dados que afeta (O Módulo/Aba alvo).
3. **Status da Alteração**: Progress bar das revisões do QA Agent.
4. **Readiness Card**: Todos os checks cruzados (Verde/Vermelho).
5. **O Que Melhora / O Que Piora**: Texto claro explicativo via LLM sobre Tradeoffs do Merge. Ex: "*Mais latência, mas precisão completa contra Overfit*". 
6. **Riscos Residuais Detetados**: Quais variáveis podem explodir no Cloud da B3 ao aplicar? 
7. **Teste Físico de Rollback**: Log da simulação diária provando que Rollback responde de pronto.
8. **Botões Executivos Duros:**
   - `[ PROMOTE ]`: Empurra o Candidato -> Prod e o torna a nova Baseline.
   - `[ FREEZE ]`: Congela módulo em Beta/Canary.
   - `[ ROLLBACK_NOW ]`: Detona as rotas em HML e aponta ao Baseline Estável.
