# SKILL: notebooklm-integracao

**Papel**: Skill Nativa Global. Atua como "Base de Dados Consultiva Rápida e Briefing Técnico".  
**Robustez**: Média. Altamente eficiente para resumos, mas baseada em inferência RAG (Retrieval-Augmented Generation), logo carrega viés cognitivo passível de alucinação.  
**Limitações**: Não é e jamais poderá ser utilizada como Fonte Oficial de Controle (SSOT). O output desta ferramenta nunca deve contradizer hard-rules no `task_principal.txt`.  
**Ativação**: Pode ser ativada como Camada Auxiliar em qualquer projeto do ecossistema Antigravity.

---

## 1. Diretriz de Uso Estrutural
O NotebookLM é utilizado como um assistente de "banco de dados estático longo" para otimizar processamento focado na janela de contexto de IA.
- **QUANDO USAR**: Analisar logs gigantescos com documentações de APIs (`.pdf`, extensas wikis referenciadas em repositórios massivos) ou fazer brainstorming/diagnósticos teóricos cruzados.
- **QUANDO NÃO USAR**: Tomar decisões finais sobre status de tarefa, gerenciar código em tempo real, gerenciar versões de blueprint e armazenar cronograma. Todas as decisões lógicas geradas pelo NotebookLM devem passar pelo "Gate de Arquitetura Viva" (`governanca-institucional`) antes de serem injetadas no projeto.

## 2. Padrão Arquitetural de Notebooks (Exemplo: CLIMB)
Para estruturar o ambiente do NotebookLM associado ao projeto sem criar caos em massa, todo upload obedece aos seguintes cadernos separados isoladamente:

### Notebook 1 — Governança e Arquitetura Institucional
*O cérebro político e o esqueleto macro.*
- **Fontes Base Obrigatórias**: PRD, Blueprint de Integração, `task_principal.txt`, `historico_execucao.txt` e o `implementation_plan.md` vigente.

### Notebook 2 — Infraestrutura, API e DB (Make + Supabase)
*O cérebro mecânico transacional.*
- **Fontes Base Obrigatórias**: Documentação em PDF exportada do Hub do Make / Supabase (Rate Limits, SDK, etc.), o playbook `make-api-operacao\SKILL.md` global e `schemas` estáticos do usuário.

### Notebook 3 — Trading, Scripts de Ação e Setup Parametrizado (Core / Pine)
*O cérebro das regras de negócio.*
- **Fontes Base Obrigatórias**: Playbooks sobre a estratégia ou setup operacional (O que o TradingView faz, logs de `PineScript`, regras matemáticas para gatilhos ou "Setup T9/T10" legados). Contém apenas como as regras são aplicadas na execução em massa.

## 3. Gestão de Isolamento (Anticorrupção de Arquivo)
Nunca permita que um relatório gigantesco ("Deep Dive") exportado do NotebookLM seja despejado num `task.md` local, pois isso transformaria a anotação em um "Artefato Paralelo" que a política de Governança Institucional irá banir e deletar em massa. Mantenha as consultas pontuais e efêmeras.
