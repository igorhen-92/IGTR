# SKILL: make-api-operacao

**Papel**: Skill Operativa Principal. Desloca a mecânica cega para integração real API-First com o ecossistema Make.com.  
**Robustez**: Máxima, se operada estritamente dentro das restrições V2. Depende fortemente de tokens protegidos por `Authentication: Token`.  
**Limitações**: Não desenha visualmente cenários, limitando-se apenas ao suporte estrutural da hierarquia Make SAAS.

---

## 1. Mínimos Endpoints Prioritários (API v2)
Todos os endpoints listados baseiam-se na URL base: `https://eu2.make.com/api/v2` ou `us2.make.com` de acordo com a conta do usuário. Requer autenticação via Header de Token.

- **Auditoria de Data Stores**:
  - GET `/data-stores`: Lista todos os repositórios lógicos de dados.
  - GET `/data-structures/{id}`: Retorna a tipificação estrita de uma store, essencial para cross-checking com Blueprints.
- **R/W Operacional**:
  - GET `/data-stores/{id}/data`: Ler os registros existentes (Teste).
  - POST / PUT `/data-stores/{id}/data`: Upsert Real.

## 2. Matriz de Capacidade Oficial (Support Matrix)
O que você DEVE fazer com a API vs. O que você NÃO PODE:
- **✅ SUPORTADO**: 
  - Comparar esquemas com precisão estrutural absoluta.
  - Gravação transacional (Upsert) rastreável para testes de payload.
  - Recuperação programática e deleção.
- **🚫 NÃO SUPORTADO**:
  - Geração visual de roteiro no canvas por API genérica.
  - Acionamento direto síncrono de Webhook genérico sem payload injetado num Trigger válido.

## 3. Fluxo Padrão de Auditoria (Audit Flow Obrigatório)
Para dar uma Store do Make como funcional, você NÃO pode auditar pela "Interface". Aplique o loop estrito em 6 passos abaixo:
1. **Locate Store**: Capture o Data Store ID.
2. **Locate Structure**: Encontre o Data Structure ID da respectiva Store.
3. **Compare Schema**: Execute `GET` sobre o Structure e compare json keys against the local `schemas_v1.txt`.
4. **Escrever Teste**: Execute um payload `POST` fake preenchendo todos os specs adequadamente.
5. **Ler de Volta**: Recupere via `GET` procurando a string/timestamp inserida. Se voltar = OK.
6. **Loggar**: Escreva no terminal na formatação de evidência exata abaixo.

## 4. O Formato de Log Padronizado
Sempre que concluir o passo 5 do Fluxo de Auditoria, documente o extrato no Walkthrough ou no Histórico como o formato exato a seguir:
`[AUDIT MAKE] StoreID: {id} | Schema Match: {true/false} | Record W/R Test: {Success/Fail} | Fallback Activated: {true/false}`

## 5. Critério Extremo de Fallback (Trigger `webscraping-operacao`)
Seção restritiva: A ferramenta de Web Scraping e a IA Visual só estão liberadas para inspecionar Make.com pela UI (Tela) se:
1. O End-Point oficial v2 retornar `501 Not Implemented`.
2. A documentação (developers.make.com) sentenciar que uma configuração vital só é visível pela UI.
3. Se um endpoint retornar continuamente `403` ou `429` intratáveis pelo back-off algoritmico estipulado das Skills.
Invoque essa medida apenas como último recurso.
