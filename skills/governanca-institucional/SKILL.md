# SKILL: governanca-institucional

**Papel**: Skill Nativa Global e Obrigatória. Atua como o "Sistema Nervoso Central" do projeto.  
**Robustez**: Máxima. Funde as regras locais do ecossistema com os "Safety Gates" provindos do padrão `yes-md`.  
**Limitações**: Não executa código independentemente. A IA precisa invocar sua aderência no pensamento lógico.  
**Custo de Contexto**: Baixo (< 1000 palavras).  

---

## 1. Regra Absoluta da Verdade (SSOT Strictness) e Limpeza de Artefatos
- Os únicos arquivos de controle válidos para a gestão do projeto são:
  - `task_principal.txt`
  - `historico_execucao.txt`
  - `implementation_plan.md`
- O `walkthrough.md` pode existir apenas como evidência ou relatório, e nunca como concorrente de task.
- **LIMPEZA DE ARTEFATOS PARALELOS (OBRIGATÓRIA)**: É parte da higiene estrita do projeto identificar, bloquear e banir artefatos paralelos. 
  - Toda rotina da IA deve rejeitar a criação ou manutenção de arquivos formatados como `task.md.resolved`, `walkthrough.md.resolved`, ou afins criados por fluxos sistêmicos.
  - Se encontrados: A IA classifica-os como não-oficiais, loga o expurgo no histórico e exige do script hospedeiro (via bash se possivel) a limpeza terminal desses lixos, salvando o `task_principal.txt` intacto. Nenhuma IA ou fluxo poderá usar esses arquivos banidos como fonte.
## 2. Hard Gates da Arquitetura
1. **Gate de Arquitetura Viva**: Nenhuma implementação divagará do PRD ou Blueprint sem um pivot documentado no `historico_execucao.txt`.
2. **Gate de Evidência Mínima**: Qualquer afirmação de "sucesso" sem prova cabal (logs formatados `200 OK`, screenshots de feedback de subagentes autônomos ou links para hashes de commit) será rejeitada.
3. **Gate de Capacidade**: Pare o fluxo se você ameaçar custos de rate limits na AWS/Make/Supabase ou se detectar que um endpoint entrou num circuito de loop fechado.

## 3. O Loop de Trabalho (Plan > Execute > Evidence)
- **Checklist de Fim de Sessão**: Antes de finalizar um turno e entregar ao usuário, garanta que:
    - [ ] Você consultou e alterou *apenas* o `task_principal.txt`. Nenhuma anotação vital ficou esquecida em rascunhos.
    - [ ] Suas falhas (de endpoints, build, etc.) estão escritas claramente e não omitidas ("Tudo certo!" quando houve "warnings" ocultos está banido).
    - [ ] A sua evidência está clara e anexada localmente via diretórios em que reside como `\logs\` ou `\evidence\`.

## Referências de Rota
- **Origem da Verdade**: Sempre `task_principal.txt`. Respire este arquivo como seu norte.
