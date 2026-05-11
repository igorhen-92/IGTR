# SKILL: webscraping-operacao

**Papel**: Fornecimento da capacidade de Web Scraping visual. Operação de risco (Risco Lógico Elevado).  
**Robustez**: Baixa a Média. Estruturas web mudam passiva e ativamente, destruindo fluxos não tipificados e cegos.  
**Limitações**: Esta skill é o **Fallback de Última Posição**. Só será alocada para resgate visual de dados caso a documentação, APIs e logs provem-se indisponíveis.

---

## 1. Regra Proibitiva de Ativação
Sempre que uma tarefa orientar a extrair algo visualmente, certifique-se, antes:
1. Revisei a documentação da ferramenta envolvida (Ex: Make.com, TradingView) contra uma rota da API?
2. Enviei um request REST com as chaves locais e validei que o dado desejado não vem mesmo com `?format=full` ou headers expandidos?
3. Há documentação explícita negando suporte ao campo via API nativa?
**Se NÃO para estas 3, o scraping é VETADO. Prossiga via API nativa**.

## 2. Padrões de Evidências em Raspagem (Quando Autorizada)
Uma vez quebrado o vidro e em uso do scraping:
- Você deve coletar e registrar exaustivamente o `source`, a `URL` exata e o seletor XPath ou CSS no `historico_execucao.txt`. Ex: *(Extraído de table > tr > td.x-label)*
- Notifique que a operação tornou o processo mais arriscado (Gate de Avaliação Contínua e Manutenção).

## 3. Prevenção de Caos Dinâmico
- Ferramentas como o Make usam virtualizado React/Vue render-tree. Isso cria IDs que mudam (ex: `#q-app > div.q-layout > .q-dialog-abc123d`).
- Nunca usar Selectors absolutos baseados em IDs randômicos. Foque em Inner Text, Role e Aria attributes estabilizados como âncoras se o uso for inevitável.
- Avalie transformar esse "fallback de scraping" em um fluxo via API (mesmo que restrito/beta interno da ferramenta) na próxima versão da arquitetura do projeto.
