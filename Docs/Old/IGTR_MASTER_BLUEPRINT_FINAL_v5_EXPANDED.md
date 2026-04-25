# IGTR — MASTER BLUEPRINT FINAL (VERSÃO REVISADA E INTEGRADA)

## Status do documento
- Versão: Final consolidada após revisão integral do Conselho e da Diretoria
- Escopo: Seções 1 a 7
- Nível: institucional, detalhado, orientado à execução e à produção
- Propósito: servir como documento-mãe para arquitetura, desenvolvimento, testes, governança, operação, produção e evolução do IGTR

---

# SUMÁRIO

1. Identidade do Sistema  
2. Governança: Conselho, Diretoria e Regime de Decisão  
3. Arquitetura Técnica  
4. Radares, Métricas, Indicadores e Setups  
5. Fluxo Operacional, Decisão e Interação  
6. Arquitetura de Dados, Processos de Dados, Testes e Health Validation  
7. Roadmap Institucional de Implementação  

---

# 1. IDENTIDADE DO SISTEMA

## 1.1 Nome
**IGTR**

Nome curto, memorável e com vocação de sistema/produto.

---

## 1.2 O que é o IGTR

O IGTR é uma plataforma proprietária de inteligência de trading orientada à geração, avaliação, priorização, explicação e acompanhamento de setups operacionais em ações brasileiras.

Ele foi concebido para começar como sistema de uso pessoal e evoluir para um produto escalável, com capacidade futura de distribuição por assinatura, app ou interface especializada.

O IGTR não é:
- apenas um conjunto de indicadores;
- um script de TradingView;
- uma automação isolada;
- ou um prompt dependente de ferramenta externa.

O IGTR é um **sistema multicamada de decisão**, com:
- dados,
- features,
- radares,
- setups,
- ranking,
- risco,
- capital,
- execução,
- auditoria,
- testes,
- health checks,
- readiness para produção.

---

## 1.3 Propósito

Construir um sistema capaz de transformar dados de mercado em decisões estruturadas, auditáveis, reproduzíveis, testáveis e operacionalmente úteis, reduzindo subjetividade e elevando consistência na tomada de decisão.

---

## 1.4 Missão

Converter sinais de mercado em inteligência acionável com governança, versionamento, rastreabilidade, qualidade quantitativa e capacidade real de produção.

---

## 1.5 Visão de longo prazo

Evoluir o IGTR de um motor de decisão pessoal para uma plataforma escalável de inteligência operacional de mercado, capaz de:

- suportar múltiplos estilos de setup;
- operar swing trade, intraday e modelos futuros;
- integrar dados históricos, gratuitos e tempo real;
- oferecer experiência mobile completa;
- permitir manutenção contínua assistida por IA;
- e se tornar um ativo de software comercializável.

---

## 1.6 Problema que o IGTR resolve

Ferramentas de mercado existentes ajudam em visualização, mas não resolvem de forma integrada:

- gestão multiativo;
- consolidação multicamada de sinais;
- governança de setup e versão;
- ranking institucional de oportunidade;
- rastreabilidade completa da decisão;
- disciplina de testes;
- operação 24/7;
- readiness para produção;
- manutenção evolutiva segura.

O IGTR existe para preencher essa lacuna.

---

## 1.7 Objetivos do sistema

### 1.7.1 Objetivos funcionais

O IGTR deve:
- gerar setups de swing trade;
- evoluir para setups intraday;
- suportar múltiplos setups simultâneos;
- avaliar ativos a partir de múltiplos radares;
- consolidar score e ranking;
- gerar recomendações de ação;
- permitir ajuste remoto de parâmetros;
- registrar decisões, overrides e resultados;
- gerar relatórios e alertas consumíveis via Telegram e, futuramente, front mobile.

### 1.7.2 Objetivos técnicos

O IGTR deve ser:
- modular;
- desacoplado de provider de dados;
- versionado ponta a ponta;
- auditável ponta a ponta;
- observável;
- testável com automação;
- apto a replay;
- apto a produção;
- compatível com manutenção assistida por IA;
- robusto contra erro de desenvolvimento.

### 1.7.3 Objetivos de negócio

O IGTR deve:
- reduzir dependência do TradingView como motor lógico;
- substituir limitações do Pine Script por arquitetura flexível;
- criar um ativo tecnológico proprietário;
- validar valor em uso pessoal;
- e abrir caminho para SaaS, assinatura ou distribuição futura.

---

## 1.8 Produção obrigatória

### Decisão do Conselho
A entrada em produção não é opcional. O projeto deve nascer orientado à colocação em operação real.

### O que isso significa
Toda decisão arquitetural precisa responder à pergunta:
> “Isso facilita ou dificulta levar o IGTR para produção com segurança, observabilidade e controle?”

### Implicações obrigatórias
O sistema deve nascer preparado para:
- testes automatizados;
- health checks;
- readiness gates;
- logging estruturado;
- rollback;
- canário quando aplicável;
- e documentação suficiente para operação e manutenção.

---

## 1.9 Manutenção assistida por IA

### Decisão do Conselho
O IGTR deverá permitir manutenção, revisão, diagnóstico e evolução assistidos por IA, incluindo Antigravity, desde que toda mudança siga os gates formais do sistema.

### Regras
É permitido à IA:
- gerar código;
- revisar código;
- propor refatorações;
- criar testes;
- gerar documentação;
- analisar falhas;
- sugerir melhorias.

É proibido:
- usar IA como runtime de produção;
- promover alteração sem testes e validação;
- permitir alteração de lógica crítica sem registro e aprovação.

### Implicações arquiteturais
O sistema precisa oferecer:
- documentação forte;
- contratos claros;
- data dictionary;
- pipeline catalog;
- test matrix;
- lineage;
- validation reports;
- e readiness gates.

---

## 1.10 Papel do TradingView

### Decisão do Conselho
TradingView pode ser usado como:
- camada de visualização;
- apoio à confirmação;
- referência gráfica.

TradingView não será:
- motor principal do sistema;
- camada central de lógica;
- ou base de governança do IGTR.

Pine Script não será a linguagem central da plataforma.

---

## 1.11 Princípios inegociáveis

1. **Desacoplamento de provider**  
   Nenhuma regra crítica pode depender diretamente da forma específica de um fornecedor de dados.

2. **Modularidade**  
   Cada módulo deve ser substituível, evoluível e testável isoladamente.

3. **Auditabilidade ponta a ponta**  
   Toda decisão deve ser rastreável até:
   - provider,
   - dado base,
   - feature,
   - radar,
   - setup,
   - parâmetro,
   - execução,
   - ação humana,
   - resultado.

4. **Versionamento completo**  
   Setups, radares, features, parâmetros, regras e decisões precisam ser versionados.

5. **Controle remoto**  
   O sistema precisa aceitar ajustes sem redeploy sempre que razoável.

6. **Production-ready desde a origem**  
   Não serão aceitas escolhas que criem um laboratório incapaz de entrar em produção.

7. **Evolução contínua assistida por IA**  
   O sistema precisa permitir melhoria incremental com supervisão, gates e rastreabilidade.

8. **Separação entre lógica e visualização**  
   Visualização é interface; lógica é arquitetura.

9. **Escalabilidade progressiva**  
   O sistema deve começar simples, sem impedir expansão.

10. **Mitigação de erro de desenvolvimento**  
    Toda mudança crítica precisa ser cercada por contratos, testes, relatórios e gates.

---

## 1.12 Escopo inicial

- foco inicial em swing trade;
- uso pessoal;
- dados históricos e gratuitos;
- ranking e score de oportunidades;
- decisão humana apoiada pelo sistema;
- Telegram como interface inicial;
- arquitetura pronta para dados em tempo real e intraday no futuro.

---

## 1.13 Escopo futuro

- intraday avançado;
- trades e book;
- integração Cedro ou equivalente;
- front mobile/PWA;
- automação parcial;
- multiusuário;
- monetização.

---

## 1.14 Como esta seção será testada

### Testes de aderência
- toda promessa da Seção 1 deve aparecer nas Seções 2 a 7;
- todo princípio deve ter reflexo arquitetural e operacional;
- nenhum objetivo funcional pode ficar sem representação em dados, pipeline ou interface.

### Health documental
- percentual de objetivos sem owner;
- percentual de princípios sem correspondência em arquitetura;
- percentual de promessas sem critério de teste.

### Critério de aceite
A Seção 1 só é aprovada se o resto do blueprint for capaz de materializá-la.

---

# 2. GOVERNANÇA: CONSELHO, DIRETORIA E REGIME DE DECISÃO

## 2.1 Objetivo da governança

A governança do IGTR existe para garantir:
- coerência;
- disciplina;
- priorização;
- responsabilidade;
- rastreabilidade;
- e proteção contra improvisação técnica.

---

## 2.2 Estrutura de governança

O IGTR será governado por:
1. Conselho
2. Diretoria
3. Registros formais de decisão
4. Política de mudança e promoção
5. Operating model contínuo de revisão

---

## 2.3 Conselho

### 2.3.1 Presidente do Conselho
**Responsabilidade**
- arbitrar conflitos;
- preservar coerência global;
- decidir trade-offs entre tempo, custo, risco e robustez.

**O que precisa produzir**
- decisões finais;
- priorização formal;
- veto quando necessário.

**Como é auditado**
- registro em `governance_decisions`;
- coerência entre decisões e blueprint final.

---

### 2.3.2 Conselheiro de Estratégia Quant
**Responsabilidade**
- defender integridade quantitativa;
- impedir simplificações destrutivas;
- proteger o valor dos setups.

**Como participa**
- revisa features;
- revisa radares;
- revisa setup logic;
- revisa replay e regressão.

**Como é auditado**
- presença de testes quantitativos;
- golden scenarios;
- versionamento de setup.

---

### 2.3.3 Conselheiro de Produção e Resiliência
**Responsabilidade**
- garantir que o projeto chegue em produção;
- vetar escolhas frágeis;
- exigir observabilidade, rollback e readiness.

**Como participa**
- revisa operação;
- revisa deployment;
- revisa health;
- revisa incident response.

**Como é auditado**
- smoke tests;
- readiness gates;
- rollback readiness.

---

### 2.3.4 Conselheiro de Finanças e Eficiência
**Responsabilidade**
- proteger ROI técnico;
- mitigar custo invisível;
- vetar overengineering e retenção desnecessária.

**Como participa**
- revisa dados, infra, observabilidade e IA sob ótica de custo sistêmico.

**Como é auditado**
- storage growth;
- custo por pipeline;
- custo por ambiente;
- custo de complexidade.

---

## 2.4 Diretoria

### 2.4.1 Diretor de Arquitetura de Sistemas
**Missão**
Definir e preservar a arquitetura global do IGTR.

**O que deve fazer**
- definir fronteiras;
- definir contratos;
- impedir acoplamento indevido;
- manter integridade das camadas;
- formalizar ADRs.

**O que produz**
- architecture decisions;
- component standards;
- regras de desacoplamento.

**Como será testado**
- contratos entre camadas;
- ausência de dependência indevida;
- aderência do componente ao padrão obrigatório.

---

### 2.4.2 Diretor de Dados de Mercado
**Missão**
Garantir integridade, completude, frescor e governança da camada de dados.

**O que deve fazer**
- definir providers;
- definir normalização;
- validar qualidade do dado;
- validar retenção;
- garantir lineage.

**O que produz**
- data quality checks;
- pipeline ownership;
- data contracts;
- market data policy.

**Como será testado**
- freshness;
- completeness;
- duplicates;
- schema consistency;
- timestamp ordering.

---

### 2.4.3 Diretor de Engenharia Quantitativa
**Missão**
Transformar leitura de mercado em inteligência quantitativa consistente.

**O que deve fazer**
- definir features;
- definir radares;
- definir setup logic;
- definir score e vetos;
- proteger replay e regressão.

**O que produz**
- feature catalog;
- radar logic;
- setup rules;
- golden scenarios.

**Como será testado**
- fórmulas;
- score esperado;
- veto;
- regressão quantitativa.

---

### 2.4.4 Diretor de Backend e Plataformas
**Missão**
Transformar arquitetura e dados em serviços operacionais e APIs confiáveis.

**O que deve fazer**
- estruturar jobs, workers e APIs;
- garantir integração entre módulos;
- definir retries e idempotência;
- garantir padronização técnica.

**Como será testado**
- integração;
- idempotência;
- retries;
- API contract;
- pipeline_runs consistentes.

---

### 2.4.5 Diretor de Infraestrutura, SRE e Operação
**Missão**
Assegurar que o sistema possa ser implantado, observado, recuperado e mantido em produção.

**O que deve fazer**
- definir deploy model;
- definir monitoramento;
- definir alertas;
- definir readiness;
- definir rollback/canário.

**Como será testado**
- liveness;
- readiness;
- alerting;
- smoke;
- recovery simulation.

---

### 2.4.6 Diretor de Produto e Mobile Decisioning
**Missão**
Garantir que o sistema seja utilizável pelo operador e pronto para evoluir para front mobile.

**O que deve fazer**
- estruturar payload de relatórios;
- definir UX do Telegram;
- preparar visão de mobile app;
- garantir consistência entre ranking, ação e explicação.

**Como será testado**
- payload completo;
- ação coerente;
- consistência entre decisão e mensagem enviada;
- interação do usuário persistida.

---

### 2.4.7 Diretor de Segurança e Governança
**Missão**
Garantir integridade de mudança, auditoria, rastreabilidade e disciplina de acesso.

**O que deve fazer**
- exigir ownership;
- exigir logs de mudança;
- exigir change approval;
- proteger parâmetros e ações críticas.

**Como será testado**
- trilha de auditoria;
- integridade de configuração;
- registro de override;
- logs de mudança.

---

### 2.4.8 Diretor de QA, Replay e Validação
**Missão**
Provar que o sistema está correto, saudável e apto à promoção.

**O que deve fazer**
- desenhar suites;
- desenhar testes por domínio;
- desenhar replay;
- desenhar smoke tests;
- desenhar readiness validation.

**Como será testado**
- cobertura de testes;
- reports gerados;
- gates sendo usados;
- baseline regression.

---

### 2.4.9 Diretor de Custo Sistêmico e Alocação de Capital
**Missão**
Proteger a eficiência econômica do sistema como um todo.

**O que deve fazer**
- controlar storage;
- controlar observabilidade;
- controlar custo de dados;
- controlar custo de IA;
- controlar custo de complexidade.

**Como será testado**
- relatórios de custo;
- crescimento por pipeline;
- retenção obedecida;
- custo invisível mapeado.

---

### 2.4.10 Diretor de Governança Operacional e Tomada de Decisão
**Missão**
Garantir que a recomendação se transforme em processo operacional seguro.

**O que deve fazer**
- definir states;
- definir overrides;
- definir freeze;
- definir blocos por risco;
- definir kill switches.

**Como será testado**
- transição de estado;
- logs de ação;
- bloqueio em risco;
- stop operacional.

---

### 2.4.11 Diretor de Processos, Produto e Documentação Técnica
**Missão**
Garantir que nada importante do IGTR exista sem processo, sem dono, sem documentação e sem teste.

**Exigência central desta diretoria**
Cada item crítico precisa responder claramente:
1. o que deve ser feito;
2. por que deve existir;
3. como funciona ponta a ponta;
4. como será desenvolvido;
5. como será testado;
6. como será monitorado;
7. como falha;
8. como se recupera;
9. quem aprova;
10. onde impacta a arquitetura.

**Como participa**
- revisa todas as seções;
- força vínculo entre blueprint e implementação;
- exige artefatos derivados.

**Como será testado**
- presença de documentação mínima por item;
- aderência entre blueprint e catálogo de componentes;
- aderência entre pipeline e dono;
- aderência entre tabela e processo.

---

### 2.4.12 Diretor de Inovação, IA e Vantagem Competitiva
**Missão**
Guiar uso de IA e diferenciação sem comprometer confiabilidade.

**O que deve fazer**
- desenhar guardrails para uso de IA;
- preparar maintenance-assisted workflow;
- identificar vantagens de produto.

**Como será testado**
- mudança por IA passando por gates;
- ausência de alteração silenciosa;
- melhoria acompanhada por regressão.

---

## 2.5 Operating model da Diretoria

Cada diretoria deve operar com:
1. mandato formal;
2. checklist executivo;
3. critérios de veto;
4. artefatos que produz;
5. métricas de saúde da sua área;
6. matriz de teste aplicável;
7. matriz de documentação aplicável.

---

## 2.6 Registros formais de governança

### governance_decisions
Usado para:
- registrar decisões do conselho;
- registrar aprovações;
- registrar vetos.

### system_changes_log
Usado para:
- registrar mudanças em componente, lógica ou configuração;
- armazenar antes/depois;
- rastrear autor e motivação.

### architecture_decision_records
Usado para:
- preservar decisões arquiteturais;
- registrar alternativas consideradas;
- evitar reabrir decisões por esquecimento.

---

## 2.7 Como esta seção será testada

- todo componente crítico deve ter owner;
- toda mudança crítica deve gerar registro;
- toda decisão arquitetural relevante deve ter ADR;
- toda política de promoção deve ter gate associado;
- toda área crítica do sistema deve ter diretoria responsável.

---

# 3. ARQUITETURA TÉCNICA

## 3.1 Objetivo

Definir uma arquitetura que permita:
- começar barato;
- validar com dados gratuitos;
- escalar depois;
- absorver dados em tempo real;
- operar múltiplos setups;
- ser observável e auditável;
- e suportar produção.

---

## 3.2 Princípio central da arquitetura

A arquitetura do IGTR será organizada por **tipo de decisão e fluxo de informação**, não por ferramenta específica.  
Isso significa que:
- swing e intraday compartilham espinha dorsal;
- provider é plugável;
- feature layer é universal;
- decisão é governada por setup versionado;
- entrega e operação são desacopladas da lógica.

---

## 3.3 Arquitetura em camadas

1. Data Providers  
2. Data Normalization  
3. Market Store  
4. Feature Engine  
5. Radar Engine  
6. Strategy / Decision Engine  
7. Delivery Layer  
8. Operations & Observability  

---

## 3.4 Padrão obrigatório de componente

Todo componente do IGTR deve possuir:
- nome;
- objetivo;
- owner;
- inputs;
- outputs;
- dependências;
- falhas esperadas;
- retries/fallback;
- testes aplicáveis;
- health checks aplicáveis;
- documentação mínima.

Esse padrão se aplica a:
- provider,
- pipeline,
- feature calculator,
- radar,
- setup,
- API,
- job,
- relatório,
- comando remoto.

---

## 3.5 Camada 1 — Data Providers

### O que deve ser feito
Criar uma interface comum para qualquer fonte de dados de mercado.

### Por que
Para que o sistema possa começar com dados gratuitos e evoluir para Cedro ou outro vendor sem reescrever as camadas superiores.

### Como funciona ponta a ponta
1. provider busca ou recebe o dado bruto;
2. provider registra ingestão;
3. provider entrega payload para a camada de normalização;
4. camadas superiores jamais conhecem o formato nativo do provider.

### Contratos mínimos
- get_historical_bars
- get_latest_quote
- subscribe_quotes
- subscribe_trades
- subscribe_book
- get_market_context
- get_instrument_metadata

### Como será testado
- testes de contrato;
- testes de schema;
- testes de falha de provider;
- testes de fallback;
- testes de compatibilidade entre providers.

---

## 3.6 Camada 2 — Data Normalization

### O que deve ser feito
Padronizar todo dado vindo de qualquer provider em entidades canônicas.

### Por que
Sem normalização, feature engine, radares e decision engine ficariam acoplados a payloads externos.

### Como funciona ponta a ponta
1. recebe payload do provider;
2. valida estrutura;
3. padroniza campos;
4. gera entidade canônica;
5. envia para persistência e cache.

### Entidades canônicas
- Instrument
- QuoteSnapshot
- TradeEvent
- BookSnapshot
- Bar1m
- Bar15m
- MarketContextSnapshot

### Como será testado
- coercão de tipos;
- ordering temporal;
- dados obrigatórios;
- integridade de OHLC;
- handling de nulos.

---

## 3.7 Camada 3 — Market Store

### O que deve ser feito
Separar estado quente de persistência histórica.

### Por que
A latência de uso operacional é diferente da necessidade de replay e auditoria.

### Como funciona ponta a ponta
- Redis recebe snapshots, estados, cache e filas;
- Postgres recebe persistência relevante, histórica e auditável;
- camadas acima podem ler snapshots ou histórico conforme o caso.

### Como será testado
- gravação correta;
- leitura correta;
- consistência;
- retenção;
- degradação controlada.

---

## 3.8 Camada 4 — Feature Engine

### O que deve ser feito
Transformar market data e market context em features quantitativas versionadas e reutilizáveis.

### Por que
A vantagem estrutural do IGTR está na quality layer de features, não em indicadores isolados.

### Como funciona ponta a ponta
1. lê market data normalizado;
2. lê contexto de mercado;
3. calcula feature set por timeframe e versão;
4. persiste features;
5. disponibiliza para radares.

### Como será testado
- fórmulas;
- regressão matemática;
- comparações entre versões;
- golden datasets;
- replay.

---

## 3.9 Camada 5 — Radar Engine

### O que deve ser feito
Converter feature sets em sinais especializados e explicáveis.

### Por que
Radares separam inteligência em módulos e permitem comparação, evolução e troubleshooting.

### Como funciona ponta a ponta
1. radar seleciona features de entrada;
2. aplica lógica;
3. gera score, confidence, veto_flag e explicação;
4. persiste resultado.

### Como será testado
- score esperado;
- veto esperado;
- decomposition/breakdown;
- consistência com feature set;
- regressão por versão.

---

## 3.10 Camada 6 — Strategy / Decision Engine

### O que deve ser feito
Consolidar sinais de radar sob um setup versionado, aplicando pesos, vetos, políticas de risco e ranking.

### Por que
Sem esse engine, o sistema vira um mosaico de sinais sem regra unificada.

### Como funciona ponta a ponta
1. carrega setup ativo;
2. carrega radares vinculados;
3. combina scores;
4. aplica vetos;
5. calcula score final;
6. classifica ativo;
7. gera trade box;
8. gera ranking e não-ranking.

### Como será testado
- cálculo de score final;
- classificação;
- ranking;
- mudança de ranking;
- consistência com setup_version;
- consistency between radar_signals and decisions.

---

## 3.11 Camada 7 — Delivery Layer

### O que deve ser feito
Entregar recomendações e relatórios de forma utilizável.

### Por que
Sem delivery, o sistema não se converte em ação.

### Como funciona ponta a ponta
1. decisão é produzida;
2. payload é renderizado;
3. Telegram entrega relatório/alerta;
4. usuário interage;
5. ação é registrada.

### Fase inicial
Telegram:
- relatórios;
- alertas;
- comandos;
- decisões rápidas.

### Fase futura
Front mobile:
- dashboard;
- histórico;
- risco;
- ranking;
- controle de parâmetros;
- relatórios detalhados.

### Como será testado
- payload rendering;
- consistência com DB;
- sucesso de envio;
- fallback;
- persistência de interação.

---

## 3.12 Camada 8 — Operations & Observability

### O que deve ser feito
Criar a camada operacional que mantém o sistema saudável, detectável e recuperável.

### Por que
Sem observabilidade, não existe produção séria.

### Como funciona ponta a ponta
- scheduler e jobs disparam;
- workers executam;
- logs e métricas são emitidos;
- health checks avaliam estado;
- alerts disparam quando necessário;
- readiness gates controlam promoção.

### Como será testado
- liveness;
- readiness;
- pipeline health;
- error rate;
- canário;
- rollback readiness.

---

## 3.13 Fluxo técnico ponta a ponta

1. dado entra pelo provider;  
2. payload é normalizado;  
3. snapshot vai para Redis e/ou persistência para Postgres;  
4. features são calculadas;  
5. radares executam;  
6. decision engine consolida;  
7. delivery envia;  
8. logs, lineage e reports são gravados;  
9. testes e health reports avaliam qualidade;  
10. promotion gates decidem se a versão é segura.

---

## 3.14 Como esta seção será testada

- testes de contrato entre camadas;
- integração provider → normalization;
- normalization → store;
- store/context → feature;
- feature → radar;
- radar → decision;
- decision → delivery;
- smoke end-to-end;
- component catalog coverage.

---

# 4. RADARES, MÉTRICAS, INDICADORES E SETUPS

## 4.1 Objetivo

Definir o framework institucional do IGTR para leitura do mercado, geração de oportunidade, controle de risco, uso de capital e acompanhamento de qualidade do próprio modelo.

---

## 4.2 Estrutura multicamada do modelo

O modelo do IGTR é organizado em:
1. Estratégico  
2. Mercado  
3. Técnico  
4. Risco  
5. Capital  
6. Operacional  
7. Qualidade do Modelo  

Essa estrutura é fundamental para que o sistema:
- não opere apenas com leitura superficial de preço;
- tenha contexto;
- tenha priorização;
- tenha governança de risco;
- e possa evoluir sem perder explicabilidade.

---

## 4.3 Grupo 1 — Radares Estratégicos

### 4.3.1 PRS
Componentes:
- Tendência / Técnico
- Valuation / Qualidade
- Dividendos / Eventos
- Fluxo / Mercado
- Macro / Juros / Liquidez
- Risco / Volatilidade / Correlação

**O que deve ser feito**
Criar um score estratégico composto, capaz de sintetizar a atratividade estrutural do ativo.

**Por que**
Porque um ativo pode ter desenho técnico bom e contexto estratégico ruim.

**Como funciona ponta a ponta**
1. market context e dados estruturais são consolidados;
2. cada componente do PRS recebe score;
3. scores são ponderados;
4. decomposition fica persistida.

**Como será testado**
- pesos corretos;
- componente presente;
- decomposition coerente;
- estabilidade entre versões.

---

### 4.3.2 Mapa de Regimes
Classifica:
- trend vs range;
- volatilidade;
- liquidez;
- risk-on vs risk-off.

**O que deve ser feito**
Criar um classificador de regime que influencie leitura e ação.

**Por que**
O mesmo setup se comporta de forma diferente sob regimes distintos.

**Como será testado**
- cenários históricos;
- consistência com market context snapshots.

---

### 4.3.3 Fluxo Estrangeiro
**O que deve ser feito**
Preparar a estrutura para leitura de fluxo institucional agregado.

**Por que**
Fluxo estrangeiro altera pressão em índice e setores.

**Como será testado**
- inicialmente via placeholder e documentação;
- futuramente via ingestão e data quality.

---

### 4.3.4 Rotação de Capital
**O que deve ser feito**
Detectar rotação setorial e de fatores.

**Por que**
Setor líder e alinhamento setorial influenciam priorização de ativos.

**Como será testado**
- consistência com sector_context;
- efeito em ranking.

---

## 4.4 Grupo 2 — Radares de Mercado

### Pressão Compradora / Vendedora
### Radar de Compressão
### Liquidity Vacuum
### Acceleration
### Early Accumulation
### Institutional Footprint

**O que devem fazer**
Interpretar dinâmica de fluxo, volume, aceitação e aceleração.

**Por que**
Oportunidade institucional frequentemente aparece na dinâmica de mercado antes da fotografia final do candle.

**Como funcionam**
Dependem de features de volume, microestrutura, contexto e, futuramente, trades/book mais ricos.

**Como serão testados**
- cenários conhecidos;
- thresholds;
- regressão;
- no caso de dados ricos, testes por evento.

---

## 4.5 Grupo 3 — Radares Técnicos

### Setup Fit
### Price Check
### Volume Profile / Faixa de Aceitação
### ATR e Volatilidade por Janela
### Força Relativa vs Setor e Índice
### Beta e Correlação Dinâmica

**O que devem fazer**
Validar aderência técnica do ativo ao setup.

**Por que**
Nem toda oportunidade contextual é tecnicamente executável.

**Como serão testados**
- fórmula;
- range;
- consistência com features;
- comparação entre ativos.

---

## 4.6 Grupo 4 — Radares de Risco

### Risco de Falso Rompimento
### Gap Provável D+1
### Overnight/Event Risk
### Regime de Volatilidade
### Distância até Invalidação
### Loss Break / Kill Switch

**O que devem fazer**
Medir o preço do erro e bloquear setups inseguros.

**Por que**
Trade bom com risco ruim é trade ruim.

**Como serão testados**
- gatilho de veto;
- risco final reduzindo score;
- acionamento de kill switch;
- cenários de gap.

---

## 4.7 Grupo 5 — Radares de Capital

### Position Sizing
### Reward-at-Risk
### Capital Efficiency
### Compound Acceleration Map
### RCC
### RME
### Risk Clock

**O que devem fazer**
Traduzir oportunidade em alocação responsável de capital.

**Por que**
Sem capital layer, ranking bom não vira operação boa.

**Como serão testados**
- sizing esperado;
- limite de exposição;
- capital at risk;
- consistência de RCC e RME.

---

## 4.8 Grupo 6 — Radar Operacional

### Ranking de Oportunidades
### Mudança no Ranking
### Ranking de Não Operar
### Radar de Ação Imediata
### Trade Box
### Execution Score / CBK

**O que devem fazer**
Transformar score em ação prática.

**Por que**
O operador precisa saber:
- o que fazer;
- o que observar;
- o que evitar;
- e o que mudou agora.

**Como serão testados**
- ranking;
- rank_change;
- não-operar;
- trade box completo;
- execution score consistente.

---

## 4.9 Grupo 7 — Radares Específicos do Modelo

### Monitoramento de Níveis-Chave
### Radar de Entradas Próximas (intraday)
### Liquidez Intraday
### Controle de Overtrading

**O que devem fazer**
Cobrir necessidades específicas do modelo operacional.

**Como serão testados**
- disparo correto;
- bloqueio correto;
- estado operacional;
- frequência.

---

## 4.10 Grupo 8 — Radares de Qualidade do Modelo

### Score Drivers
### Score de Deterioração
### Qualidade do Modelo
### Eficiência Real
### Tracking de Acertos/Erros e PnL

**O que devem fazer**
Monitorar o próprio desempenho do modelo.

**Por que**
Sem quality layer, o sistema continua rodando mesmo degradado.

**Como serão testados**
- consistência com closed_trades;
- rolling performance;
- deterioration triggers;
- integrity between outcome and quality metrics.

---

## 4.11 Estrutura formal de um radar

Todo radar deve ter:
- ID
- nome
- categoria
- objetivo
- inputs
- lógica
- outputs
- score
- confidence
- veto_flag
- explicação
- versão
- testes associados

---

## 4.12 Estrutura formal de um setup

Todo setup deve ter:
- setup_code
- versão
- tipo
- execution_mode
- execution_interval
- pesos
- limiares
- vetos
- regras operacionais
- status
- documentação
- testes
- baseline de replay

---

## 4.13 Setup oficial inicial

### IGTR_SWING_CORE
- tipo: swing
- versão inicial: v0.0.1
- status: experimental controlado

**Condições de entrada**
- regime favorável;
- tendência válida;
- volume aceitável;
- liquidez suficiente;
- risco controlado;
- score mínimo.

**Condições de saída**
- perda de contexto;
- quebra estrutural;
- stop;
- deterioração;
- kill switch.

**Gestão**
- parcial em 1R;
- trailing no restante;
- sizing por risco.

---

## 4.14 Como esta seção será testada

- unit tests por radar;
- contract tests radar ↔ feature;
- setup regression;
- replay histórico;
- golden scenarios;
- quant integrity report.

---

# 5. FLUXO OPERACIONAL, DECISÃO E INTERAÇÃO

## 5.1 Objetivo

Definir como o IGTR opera no dia a dia, do dado ao relatório, da recomendação à ação humana, e do resultado ao aprendizado do modelo.

---

## 5.2 Frequência operacional parametrizável

### Regra
A frequência é um parâmetro do sistema e deve ser persistida por setup/version.

### Exemplos
- swing: 15 min / 1h / diário
- intraday: 1 min / 5 min / event-driven
- replay: arbitrário

### Por que
Setups diferentes exigem ritmos diferentes.

### Como será testado
- execução correta por interval;
- coexistência de múltiplos setups;
- mudança sem redeploy;
- execution_configs respeitados.

---

## 5.3 Modos operacionais

### Batch
Usado em swing e em cálculos por janela.

### Event-driven
Usado em intraday e sinais sensíveis ao tempo real.

### Híbrido
Usado quando o contexto é batch e o timing é evento.

---

## 5.4 Estados por ativo

- IDLE
- MONITORANDO
- PRONTO
- EM_POSICAO
- DESCARTADO

**Por que**
O ativo precisa ter lifecycle operacional, não apenas score instantâneo.

**Como serão testados**
- transições válidas;
- bloqueio de transições impossíveis;
- persistência correta.

---

## 5.5 Estados globais do sistema

- NORMAL
- ALERTA
- DEGRADED
- PAUSADO

**Por que**
Para governar operação, freeze, recuperação e produção.

---

## 5.6 Pipeline operacional de decisão

1. dados entram;  
2. normalização valida;  
3. store atualiza estado;  
4. features são calculadas;  
5. radares executam;  
6. decision run consolida;  
7. ranking é montado;  
8. trade box é gerado;  
9. relatório é enviado;  
10. usuário age;  
11. ação e resultado são persistidos;  
12. qualidade do modelo é atualizada.  

---

## 5.7 Tipos de ação

- ENTRAR
- OBSERVAR
- IGNORAR
- REDUZIR
- SAIR

### Como serão testados
- coerência com score;
- coerência com trade box;
- coerência com risco;
- ação registrada.

---

## 5.8 Trade Box

### O que deve conter
- entrada
- stop
- alvos
- risco
- sizing sugerido
- múltiplo R

### Por que
Sem trade box, a recomendação não é operacionalmente acionável.

### Como será testado
- completude;
- consistência;
- vínculo com decision_id e setup_version_id.

---

## 5.9 Telegram como canal inicial

### O que deve entregar
- top oportunidades;
- alertas;
- mudanças de ranking;
- deterioração;
- comandos;
- respostas rápidas.

### Por que
É a interface mais barata e veloz para o MVP operacional.

### Como será testado
- relatório consistente;
- alertas corretos;
- comandos processados;
- fallback em falha de envio.

---

## 5.10 Front mobile futuro

### O que deve entregar
- dashboard;
- ranking;
- histórico;
- contexto;
- parâmetros;
- estado do sistema;
- controle de risco.

### Por que
É a camada necessária para produto escalável e gestão rica.

---

## 5.11 Decisão humana vs sistema

### Fase inicial
Sistema recomenda; humano decide.

### Evolução
Automação parcial sob limites formais.

### Como será testado
- ação humana registrada;
- override flag;
- ligação entre decisão, ação e resultado.

---

## 5.12 Overrides e freeze operacional

Usuário poderá:
- bloquear ativo;
- forçar ação;
- alterar modo;
- pausar setup;
- congelar execução em contexto ruim.

### Como será testado
- persistência;
- autorização;
- mudança refletida na operação;
- trilha de auditoria.

---

## 5.13 Replay e simulação

### O que deve ser feito
Permitir rerodar histórico e comparar comportamento entre versões.

### Por que
Sem replay, evolução quantitativa perde confiabilidade.

### Como será testado
- runs reprodutíveis;
- consistência entre versões;
- comparação com baselines.

---

## 5.14 Controle de risco global

Sistema monitora:
- capital total;
- capital disponível;
- capital at risk;
- exposição agregada;
- correlação;
- limites setoriais;
- número de posições.

---

## 5.15 Overtrading

### O que deve ser feito
Implementar limites e bloqueios para evitar excesso de operação.

### Como será testado
- cooldown;
- limite por período;
- freeze após sequência ruim;
- bloqueio quando qualidade do modelo deteriora.

---

## 5.16 Como esta seção será testada

- execução por setup;
- payload de Telegram;
- transição de estados;
- action logging;
- replay;
- freeze;
- ranking consistency;
- operational health report.

---

# 6. ARQUITETURA DE DADOS, PROCESSOS DE DADOS, TESTES E HEALTH VALIDATION

## 6.1 Objetivo

Definir, de forma completa, como os dados do IGTR:
- nascem;
- entram;
- são normalizados;
- são persistidos;
- geram features;
- alimentam radares;
- geram decisões;
- produzem relatórios;
- são testados;
- são monitorados;
- e sustentam produção.

Esta é a seção estrutural central do blueprint.

---

## 6.2 Princípios de dados

1. Separar dado bruto de dado derivado.  
2. Separar estado quente de histórico persistente.  
3. Separar feature de radar e radar de decisão.  
4. Tornar toda decisão rastreável até sua origem.  
5. Não permitir requisito sem representação em tabela, pipeline, catálogo ou teste.  
6. Exigir owner por tabela, pipeline e componente crítico.  
7. Exigir documentação mínima por item crítico.  
8. Exigir teste e health check por item crítico.  
9. Suportar uso pessoal inicial e evolução futura para multiusuário/produto.  
10. Mitigar erro de desenvolvimento com contratos, ADRs, baselines e gates.  

---

## 6.3 Armazenamento

### Redis
Camada quente para:
- snapshots;
- estados;
- filas;
- cache;
- ranking corrente;
- alertas pendentes;
- cooldowns e locks.

### Postgres
Fonte de verdade persistente para:
- instrumentos;
- contexto;
- candles;
- features;
- radares;
- setups;
- decisões;
- risco e capital;
- execução;
- auditoria;
- testes;
- health;
- readiness.

---

## 6.4 Domínios de dados

1. Universe & Instruments  
2. Market Data  
3. Market Context  
4. Features  
5. Radar Signals  
6. Setups & Versions  
7. Decisions & Rankings  
8. Risk & Capital  
9. Execution & Outcome  
10. Audit, Ops & Configuration  
11. Test Governance  
12. Health & Production Readiness  

---

## 6.5 Domínio 1 — Universe & Instruments

### Objetivo
Definir o universo analisável, shortlist, watchlists e listas especiais.

### Tabelas
#### instruments
- id
- ticker
- nome
- classe_ativo
- setor
- subsetor
- benchmark
- ativo
- data_inicio_cobertura
- data_fim_cobertura
- liquidity_profile
- metadata_json

#### universes
- id
- nome
- descrição
- versão
- ativo

#### universe_instruments
- id
- universe_id
- instrument_id
- data_inicio
- data_fim

#### watchlists
- id
- nome
- tipo
- escopo
- ativo

#### watchlist_items
- id
- watchlist_id
- instrument_id
- prioridade
- origem
- data_entrada
- data_saida

### Processo ponta a ponta
1. universo é criado;
2. instrumentos são vinculados;
3. watchlists são definidas;
4. ranking e execução consomem o escopo.

### Testes
- integridade de vínculo;
- vigência;
- consistência de listas;
- cobertura de universo.

### Health
- instrumentos sem setor;
- watchlists vazias indevidas;
- universe sem itens ativos.

---

## 6.6 Domínio 2 — Market Data

### Objetivo
Persistir dados de mercado normalizados.

### Tabelas
#### market_bars
- id
- instrument_id
- provider_id
- timeframe
- timestamp
- open
- high
- low
- close
- volume
- trades_count
- vwap
- source_type
- ingest_run_id

#### quote_snapshots
- id
- instrument_id
- provider_id
- timestamp
- last_price
- bid
- ask
- spread
- volume_accumulated
- liquidity_score
- ingest_run_id

#### trade_events
- id
- instrument_id
- provider_id
- timestamp
- price
- quantity
- aggressor_side
- trade_id_external
- ingest_run_id

#### book_snapshots
- id
- instrument_id
- provider_id
- timestamp
- depth_level
- bid_price
- bid_size
- ask_price
- ask_size
- ingest_run_id

### Processo ponta a ponta
1. provider coleta;
2. ingest_run registra;
3. normalização valida;
4. persistência grava;
5. snapshots podem alimentar Redis.

### Testes
- schema;
- ordenação temporal;
- duplicidade;
- freshness;
- integridade de OHLC;
- completude.

### Health
- atraso de ingestão;
- buracos de tempo;
- taxa de erro por provider;
- inconsistência de volume/preço.

---

## 6.7 Domínio 3 — Market Context

### Objetivo
Representar ambiente de mercado, regime e contexto setorial.

### Tabelas
#### market_context_snapshots
- id
- timestamp
- index_reference
- index_direction
- index_return
- volatility_regime
- liquidity_regime
- risk_regime
- foreign_flow_score
- sector_rotation_score
- macro_liquidity_score
- context_version

#### sector_context
- id
- timestamp
- setor
- relative_strength
- rotation_score
- liquidity_score
- trend_score
- context_version

### Processo ponta a ponta
1. contexto é coletado e calculado;
2. regimes são classificados;
3. scores setoriais são persistidos;
4. PRS e força relativa consomem.

### Testes
- presença de snapshot;
- coerência entre index_direction e regime;
- consistência setorial.

### Health
- contexto ausente no horário esperado;
- divergência de regime;
- dados vazios ou desatualizados.

---

## 6.8 Domínio 4 — Features

### Objetivo
Criar inteligência quantitativa universal, independente de radar e decisão.

### Tabelas
#### features
- id
- instrument_id
- timestamp
- timeframe
- feature_group
- feature_name
- feature_value
- feature_unit
- feature_version
- source_window
- feature_set_id
- calc_run_id

#### feature_sets
- id
- nome
- versão
- descrição
- ativo
- created_at

#### feature_catalog
- id
- feature_name
- feature_group
- descrição
- fórmula
- dependências
- default_timeframe
- valid_from_version
- valid_to_version

### Grupos de features

#### Preço e Tendência
- ema_9
- ema_21
- ema_50
- ema_200
- distance_to_ema
- slope_ema_21
- trend_strength_score
- hh_hl_structure_score
- regression_slope
- vwap_distance

#### Volatilidade
- atr_14
- atr_pct
- rolling_std
- range_mean
- compression_score
- expansion_score
- volatility_regime_score

#### Volume
- relative_volume
- volume_acceleration
- volume_spike_score
- cumulative_volume_ratio
- volume_trend_score
- volume_acceptance_score

#### Liquidez e Microestrutura
- spread_avg
- trades_per_minute
- liquidity_score
- slippage_estimate
- book_imbalance_score
- absorption_score
- rejection_score

#### Contexto e Força Relativa
- relative_strength_ibov
- relative_strength_sector
- dynamic_beta
- rolling_correlation_ibov
- leadership_score
- sector_rotation_alignment

#### Regime e Macro
- trend_vs_range_regime
- volatility_regime
- liquidity_regime
- risk_on_off_regime
- index_pressure_score
- macro_liquidity_score
- rates_sensitivity_score

#### Estrutura de Mercado
- breakout_proximity_score
- breakout_confirmation_score
- key_level_distance
- acceptance_zone_score
- volume_profile_score
- liquidity_vacuum_score
- acceleration_score
- early_accumulation_score

#### Risco
- stop_distance_pct
- invalidation_distance
- false_break_risk
- gap_risk_d1
- overnight_event_risk
- regime_risk_score
- kill_switch_score

#### Capital e Eficiência
- reward_at_risk
- capital_efficiency_score
- position_size_suggestion
- risk_clock_score
- rcc_score
- rme_score
- compound_acceleration_score

#### Qualidade do Modelo
- setup_fit_score
- score_deterioration
- model_quality_score
- real_efficiency_score
- rolling_win_rate
- rolling_expectancy
- rolling_drawdown
- pnl_quality_score

### Processo ponta a ponta
1. calc_run é aberto;
2. market data e context são lidos;
3. features são calculadas;
4. features são persistidas;
5. feature set fica disponível para radares.

### Testes
- fórmula;
- range;
- versionamento;
- replay;
- regressão;
- golden datasets.

### Health
- calc_run atrasado;
- feature ausente;
- valor fora de faixa;
- inconsistência entre timeframes.

---

## 6.9 Domínio 5 — Radar Signals

### Objetivo
Persistir sinais especializados produzidos por radares.

### Tabelas
#### radars
- id
- radar_code
- nome
- categoria
- descrição
- ativo

#### radar_versions
- id
- radar_id
- version
- lógica_resumida
- parâmetros_default
- status

#### radar_signals
- id
- instrument_id
- radar_id
- radar_version_id
- timestamp
- timeframe
- raw_score
- normalized_score
- confidence
- veto_flag
- explanation_json
- feature_set_id
- signal_run_id

#### prs_components
- id
- instrument_id
- timestamp
- component_name
- score
- weight

#### radar_component_breakdown
- id
- radar_signal_id
- component_name
- value
- contribution

### Processo ponta a ponta
1. radar lê feature set;
2. calcula score;
3. gera confidence e explicação;
4. persiste breakdown quando necessário.

### Testes
- score esperado;
- veto;
- explicação presente;
- decomposition;
- vínculo com feature set e radar_version.

### Health
- radar sem explicação;
- radar sem score;
- signal run incompleto;
- breakdown ausente quando obrigatório.

---

## 6.10 Domínio 6 — Setups & Versions

### Objetivo
Formalizar setups como entidades versionadas e auditáveis.

### Tabelas
#### setups
- id
- setup_code
- nome
- tipo
- objetivo
- ativo

#### setup_versions
- id
- setup_id
- version
- status
- execution_mode
- default_interval
- min_score_to_enter
- min_liquidity_required
- rules_json
- weights_json
- veto_rules_json
- created_at

#### setup_radar_bindings
- id
- setup_version_id
- radar_version_id
- peso
- obrigatório
- veto_capable

#### execution_configs
- id
- setup_version_id
- execution_interval
- mode
- active

### Processo ponta a ponta
1. setup é criado;
2. versão é aberta;
3. radares são ligados;
4. pesos e regras são persistidos;
5. execution config é definida;
6. decision engine consome.

### Testes
- peso total;
- bindings válidos;
- limiares válidos;
- frequência aplicada;
- versionamento correto.

### Health
- setup ativo sem binding;
- setup sem execution config;
- peso inválido;
- setup em execução com radar incompatível.

---

## 6.11 Domínio 7 — Decisions & Rankings

### Objetivo
Persistir a rodada de decisão e sua materialização em ranking e ação.

### Tabelas
#### decision_runs
- id
- timestamp
- setup_version_id
- execution_interval
- execution_mode
- universe_id
- system_state
- run_status

#### decisions
- id
- decision_run_id
- instrument_id
- score_final
- classificacao
- confidence
- action_type
- trade_box_json
- explanation_json
- risk_summary_json
- ranking_position

#### ranking_snapshots
- id
- decision_run_id
- instrument_id
- ranking_type
- ranking_position
- score_final
- rank_change

#### non_trade_rankings
- id
- decision_run_id
- instrument_id
- non_trade_reason
- severity_score

#### asset_states
- id
- instrument_id
- timestamp
- state
- source

### Processo ponta a ponta
1. decision_run abre;
2. cada ativo é consolidado;
3. score final é produzido;
4. ranking é calculado;
5. não-trade list é criada;
6. state é atualizado.

### Testes
- score final;
- ranking;
- rank_change;
- state transitions;
- non-trade consistency.

### Health
- decision run sem decisions;
- ranking vazio;
- state impossível;
- action_type incompatível com score.

---

## 6.12 Domínio 8 — Risk & Capital

### Objetivo
Modelar risco e uso de capital.

### Tabelas
#### risk_profiles
- id
- nome
- max_risk_per_trade
- max_total_exposure
- max_sector_exposure
- max_correlated_positions
- daily_loss_limit
- active

#### capital_states
- id
- timestamp
- capital_total
- capital_available
- capital_at_risk
- exposure_total
- correlated_exposure
- risk_clock_state

#### position_sizing_outputs
- id
- decision_id
- suggested_size
- sizing_method
- risk_amount
- expected_r_multiple
- capital_efficiency_score

#### kill_switch_events
- id
- timestamp
- scope
- trigger_type
- trigger_reason
- affected_setup_version_id
- affected_instrument_id
- severity

### Processo ponta a ponta
1. decisão é produzida;
2. perfil de risco é lido;
3. capital_state é consultado;
4. sizing é gerado;
5. kill switch pode bloquear ou degradar ação.

### Testes
- sizing;
- limite de risco;
- capital at risk;
- kill switch.

### Health
- risco acima do permitido;
- capital_state desatualizado;
- sizing inconsistente;
- kill switch não refletido na ação.

---

## 6.13 Domínio 9 — Execution & Outcome

### Objetivo
Fechar o ciclo entre decisão, ação, posição e resultado.

### Tabelas
#### user_actions
- id
- timestamp
- decision_id
- action_taken
- actor_type
- actor_id
- override_flag
- notes

#### positions
- id
- instrument_id
- setup_version_id
- opened_at
- entry_price
- stop_price
- target_json
- current_state
- origin_decision_id

#### closed_trades
- id
- position_id
- closed_at
- exit_price
- pnl
- pnl_r
- hold_time
- close_reason

#### execution_quality
- id
- position_id
- execution_score
- slippage_realized
- execution_notes

### Processo ponta a ponta
1. usuário recebe decisão;
2. ação é tomada;
3. user_action é persistida;
4. position é aberta;
5. closed_trade encerra ciclo;
6. quality layer consome resultado.

### Testes
- decision → action;
- action → position;
- position → close;
- pnl → model quality.

### Health
- action sem decision;
- position sem origem;
- closed trade sem position;
- execution quality ausente quando obrigatório.

---

## 6.14 Domínio 10 — Audit, Ops & Configuration

### Objetivo
Sustentar operação, observabilidade, configuração e reprocessamento.

### Tabelas
#### providers
- id
- nome
- tipo
- ambiente
- ativo

#### ingest_runs
- id
- provider_id
- started_at
- finished_at
- status
- rows_ingested
- errors_count
- metadata_json

#### calc_runs
- id
- run_type
- started_at
- finished_at
- status
- setup_version_id
- notes

#### pipeline_runs
- id
- pipeline_name
- started_at
- finished_at
- status
- records_processed
- errors

#### system_parameters
- id
- parameter_key
- parameter_value
- parameter_scope
- version
- active

#### remote_commands
- id
- timestamp
- command_type
- payload
- executed_flag
- executed_at
- result

#### system_logs
- id
- timestamp
- level
- component
- message
- context_json

#### alerts
- id
- timestamp
- alert_type
- severity
- target_channel
- status
- payload_json

#### report_snapshots
- id
- decision_run_id
- report_type
- channel
- rendered_payload
- sent_at

#### data_lineage
- id
- entity_type
- entity_id
- source_type
- source_id
- timestamp

#### system_snapshots
- id
- timestamp
- setup_version_id
- feature_set_id
- decision_run_id
- snapshot_payload

#### component_catalog
- id
- component_name
- component_type
- owner_role
- purpose
- inputs
- outputs
- dependencies
- failure_modes
- retries_strategy
- docs_ref

### Processo ponta a ponta
Todos os pipelines escrevem ou consultam essas estruturas para:
- observabilidade;
- rastreabilidade;
- configuração;
- auditoria;
- manutenção.

### Testes
- logs presentes;
- lineage presente;
- config válida;
- report snapshots consistentes;
- component catalog completo.

### Health
- componente sem owner;
- command pendente sem execução;
- logs ausentes;
- lineage incompleto.

---

## 6.15 Domínio 11 — Test Governance

### Objetivo
Persistir e governar o sistema de testes automatizados.

### Tabelas
#### test_suites
- id
- suite_name
- suite_type
- component_scope
- description
- active

#### test_cases
- id
- suite_id
- test_name
- test_level
- target_component
- acceptance_criteria
- expected_behavior
- active

#### test_runs
- id
- suite_id
- started_at
- finished_at
- run_status
- environment
- triggered_by
- version_reference

#### test_results
- id
- test_run_id
- test_case_id
- result_status
- severity
- observed_output
- expected_output
- failure_reason
- artifact_ref

#### validation_reports
- id
- report_type
- generated_at
- environment
- version_reference
- summary_status
- passed_count
- failed_count
- warning_count
- report_payload

#### golden_datasets
- id
- dataset_name
- description
- version
- source_reference
- active

#### golden_scenarios
- id
- scenario_name
- description
- setup_version_id
- expected_behavior
- baseline_ref
- active

#### regression_baselines
- id
- component_type
- component_ref
- version_reference
- baseline_payload
- active

### Processo ponta a ponta
1. suite é definida;
2. cases são definidos;
3. golden datasets e scenarios servem de baseline;
4. run é executado;
5. result é persistido;
6. report consolida aprovação ou falha.

### Testes da própria camada
- integridade de suites;
- run com case;
- result com report;
- baseline existente quando exigido.

---

## 6.16 Domínio 12 — Health & Production Readiness

### Objetivo
Responder continuamente:
- o sistema está saudável?
- os dados estão confiáveis?
- a versão pode ir para produção?

### Tabelas
#### component_health_checks
- id
- component_name
- check_name
- timestamp
- health_status
- latency_ms
- error_rate
- details_json

#### pipeline_health_checks
- id
- pipeline_name
- timestamp
- freshness_status
- completeness_status
- integrity_status
- throughput_status
- details_json

#### data_quality_checks
- id
- table_name
- check_type
- timestamp
- status
- affected_rows
- severity
- details_json

#### production_readiness_gates
- id
- gate_name
- environment
- version_reference
- gate_status
- evaluated_at
- required_flag
- details_json

### Processo ponta a ponta
1. componentes são monitorados;
2. pipelines são avaliados;
3. qualidade de dado é checada;
4. gates de produção são consolidados;
5. readiness report é gerado.

### Testes
- gate reprovando mudança insegura;
- pipeline degradado gerando alerta;
- health ruim bloqueando promoção.

---

## 6.17 Governança de processos de dados

### Regra central
Nenhum dado crítico pode existir sem:
- origem;
- pipeline;
- destino;
- owner;
- teste;
- health metric;
- documentação.

---

## 6.18 Pipelines oficiais de dados

### Pipeline 1 — Ingestão de Mercado Bruto
Alimenta:
- market_bars
- quote_snapshots
- trade_events
- book_snapshots

### Pipeline 2 — Contexto de Mercado
Alimenta:
- market_context_snapshots
- sector_context

### Pipeline 3 — Cálculo de Features
Alimenta:
- features
- feature_sets

### Pipeline 4 — Geração de Sinais de Radar
Alimenta:
- radar_signals
- prs_components
- radar_component_breakdown

### Pipeline 5 — Consolidação de Decisão
Alimenta:
- decision_runs
- decisions
- ranking_snapshots
- non_trade_rankings
- asset_states

### Pipeline 6 — Risco e Capital
Alimenta:
- capital_states
- position_sizing_outputs
- kill_switch_events

### Pipeline 7 — Ação do Usuário e Resultado
Alimenta:
- user_actions
- positions
- closed_trades
- execution_quality

### Pipeline 8 — Auditoria, Operação e Relatórios
Alimenta:
- system_logs
- alerts
- report_snapshots
- data_lineage
- system_snapshots
- remote_commands

### Pipeline 9 — Testes e Validação
Alimenta:
- test_suites
- test_cases
- test_runs
- test_results
- validation_reports
- golden_datasets
- golden_scenarios
- regression_baselines

### Pipeline 10 — Health e Readiness
Alimenta:
- component_health_checks
- pipeline_health_checks
- data_quality_checks
- production_readiness_gates

---

## 6.19 Matriz obrigatória de cobertura

Toda funcionalidade crítica do IGTR deve ter vínculo obrigatório com:
- seção do blueprint;
- componente;
- owner;
- tabela(s);
- pipeline;
- testes;
- health checks;
- critério de promoção.

---

## 6.20 Data Dictionary obrigatório

Cada tabela crítica deve ter:
- objetivo;
- domínio;
- origem;
- frequência;
- owner;
- pipeline de alimentação;
- campos críticos;
- retenção;
- versionamento;
- consumidores;
- riscos conhecidos;
- testes aplicáveis;
- health checks aplicáveis.

Cada campo crítico deve ter:
- nome;
- tipo;
- definição;
- unidade;
- obrigatório/opcional;
- regra de preenchimento;
- origem;
- impacto de nulidade/inconsistência.

---

## 6.21 Catálogo de artefatos derivados obrigatórios

O blueprint precisa gerar os seguintes artefatos:
1. Data Dictionary
2. Pipeline Catalog
3. Test Matrix
4. Production Readiness Checklist
5. Component Catalog
6. ADR Log
7. Runbook Operacional
8. Prompt Mestre do Antigravity
9. Prompt de QA e Auditoria
10. Prompt de Manutenção Assistida

---

## 6.22 Estratégia oficial de mitigação de erro de desenvolvimento

### Objetivo
Reduzir falhas vindas de:
- código gerado por IA;
- mudança manual mal testada;
- interpretação errada do blueprint;
- acoplamento indevido;
- regressão silenciosa.

### Mecanismos obrigatórios
1. contratos explícitos;
2. testes de contrato;
3. test matrix por domínio;
4. golden datasets e golden scenarios;
5. replay por versão;
6. snapshots de sistema;
7. ADRs e change log;
8. readiness gates;
9. rollback readiness;
10. canário quando aplicável.

---

## 6.23 Política de rollout, rollback e canário

### Rollout
Mudanças entram em produção de forma controlada.

### Rollback
Toda mudança crítica precisa de caminho de reversão.

### Canário
Novas versões devem, sempre que possível, rodar limitadamente antes de promoção ampla.

### Onde isso aparece
- production_readiness_gates
- validation_reports
- system_changes_log
- test_runs
- system_snapshots

---

## 6.24 Relatórios obrigatórios

1. **Development Validation Report**  
   Responde se o item foi desenvolvido corretamente.

2. **Data Health Report**  
   Responde se os dados estão íntegros, atualizados e completos.

3. **Quant Integrity Report**  
   Responde se features, radares e setups continuam coerentes.

4. **Operational Health Report**  
   Responde se o sistema está saudável.

5. **Production Readiness Report**  
   Responde se a versão pode ser promovida.

---

## 6.25 Critérios de promoção para produção

Nenhuma versão do IGTR pode ir para produção sem:
1. suites críticas aprovadas;
2. data quality aprovada;
3. health checks mínimos aprovados;
4. validation reports aprovados;
5. production readiness gates aprovados;
6. rollback readiness definida;
7. trilha de mudança registrada.

---

## 6.26 Estratégia de retenção

### Curto prazo
- trade_events
- book_snapshots
- quote_snapshots detalhados

### Médio prazo
- candles 1m
- features intraday
- rankings intraday

### Longo prazo
- candles 15m / 1h / diário
- setup_versions
- radar_signals agregados
- decisions
- closed_trades
- reports
- logs críticos
- ADRs
- validation reports

---

## 6.27 Estratégia de performance

1. Redis para estado atual;  
2. Postgres para histórico e governança;  
3. features pesadas pré-calculadas;  
4. agregações reaproveitadas;  
5. queries operacionais lendo snapshots sempre que possível;  
6. replay usando histórico persistente;  
7. retenção inteligente para não explodir custo.  

---

## 6.28 Como esta seção será testada

### Auditorias obrigatórias
- cobertura requisito → dado;
- cobertura tabela → processo;
- cobertura tabela → owner;
- cobertura tabela → teste;
- cobertura tabela → health;
- cobertura pipeline → origem/destino;
- coverage of component catalog;
- coverage of ADRs for decisões críticas.

### Critério de aceite
A Seção 6 só é aprovada se, para cada item crítico, existir:
- o que é;
- por que existe;
- como funciona ponta a ponta;
- como será desenvolvido;
- como será testado;
- como será monitorado;
- como falha;
- como se recupera;
- quem aprova;
- onde impacta a arquitetura.

---

# 7. ROADMAP INSTITUCIONAL DE IMPLEMENTAÇÃO

## 7.1 Objetivo

Definir a jornada do IGTR do blueprint até a produção, com disciplina, baixo risco, baixo desperdício e máxima reaproveitabilidade.

---

## 7.2 Princípios do roadmap

1. Construir em camadas, não tudo de uma vez.
2. Validar cada fase antes de avançar.
3. Não pagar custo de complexidade antes da hora.
4. Garantir que cada fase produza um artefato útil.
5. Não depender do Antigravity como runtime.
6. Toda fase deve ter:
   - entregáveis,
   - testes,
   - health,
   - critério de aceite,
   - decisão de promoção.

---

## 7.3 Fase 0 — Fundação

### Objetivo
Criar a base mínima operacional do projeto.

### O que deve ser feito
- repositório estruturado;
- convenções de pastas;
- setup de Postgres;
- setup de Redis;
- tabelas iniciais essenciais;
- ingestão de market_bars com dados gratuitos;
- logging básico;
- system parameters;
- pipeline_runs;
- component catalog inicial.

### Por que vem primeiro
Sem fundação, o projeto cresce sem trilhos.

### Como será testado
- ingestão funcionando;
- persistência correta;
- timestamps consistentes;
- pipeline run gerado;
- logging presente.

### Critério de aceite
Base de dados e ingestão inicial funcionando com estabilidade.

---

## 7.4 Fase 1 — Feature Layer Base

### Objetivo
Construir a primeira camada de inteligência quantitativa.

### O que deve ser feito
- features base:
  - EMA
  - ATR
  - volume relativo
  - força relativa
  - compressão
- feature catalog
- calc_runs
- feature sets versionados
- primeiros golden datasets

### Por que vem aqui
Sem features confiáveis, radares serão frágeis.

### Como será testado
- fórmulas;
- ranges;
- comparação com datasets conhecidos;
- regressão.

### Critério de aceite
Features reprodutíveis, documentadas e testadas.

---

## 7.5 Fase 2 — Radar Engine Inicial

### Objetivo
Construir os primeiros radares realmente utilizáveis.

### O que deve ser feito
- radares iniciais:
  - tendência
  - volume
  - compressão
  - estrutura/rompimento
  - risco simples
- radar_versions
- radar_signals
- breakdown mínimo
- primeiros golden scenarios

### Por que vem aqui
É a primeira transformação de inteligência em score especializado.

### Como será testado
- score esperado;
- explicação presente;
- veto;
- regressão de radar.

### Critério de aceite
Radares úteis, explicáveis e estáveis.

---

## 7.6 Fase 3 — Setup e Decision Engine

### Objetivo
Transformar radares em decisão operacional.

### O que deve ser feito
- setup IGTR_SWING_CORE v0.0.1;
- setup_radar_bindings;
- decision_runs;
- decisions;
- ranking_snapshots;
- non_trade_rankings;
- asset_states;
- trade_box mínimo.

### Por que vem aqui
A decisão é o primeiro valor operacional real do sistema.

### Como será testado
- score final;
- classificação;
- ranking;
- não-operar;
- replay básico.

### Critério de aceite
Sistema gera oportunidades utilizáveis com score e ranking.

---

## 7.7 Fase 4 — Telegram e Operação Assistida

### Objetivo
Colocar o sistema na mão do operador.

### O que deve ser feito
- bot Telegram;
- relatórios periódicos;
- alertas;
- comandos básicos;
- remote_commands;
- report_snapshots;
- user_actions.

### Por que vem aqui
Sem delivery, o sistema ainda não gera valor operacional diário.

### Como será testado
- payload;
- entrega;
- consistência entre decisão e relatório;
- comandos remotos persistidos.

### Critério de aceite
O usuário consegue operar o dia a dia com o IGTR.

---

## 7.8 Fase 5 — Auditoria, Lineage e Governança Forte

### Objetivo
Tornar o sistema explicável e rastreável.

### O que deve ser feito
- data_lineage;
- system_snapshots;
- ADR log;
- governance_decisions;
- system_changes_log;
- documentação de owner por componente;
- data dictionary inicial.

### Por que vem aqui
A partir daqui, o sistema deixa de ser apenas funcional e passa a ser governável.

### Como será testado
- capacidade de explicar decisão;
- trilha de mudança;
- lineage completo.

### Critério de aceite
Qualquer decisão pode ser auditada ponta a ponta.

---

## 7.9 Fase 6 — Testes Automatizados e Health Validation

### Objetivo
Blindar o sistema contra regressão e erro silencioso.

### O que deve ser feito
- test_suites;
- test_cases;
- test_runs;
- test_results;
- validation_reports;
- data_quality_checks;
- component_health_checks;
- pipeline_health_checks;
- readiness gates;
- regression baselines.

### Por que vem aqui
Antes de produção, o sistema precisa provar correção e saúde.

### Como será testado
- execução de suites;
- geração de reports;
- gate reprovando erro real;
- smoke end-to-end.

### Critério de aceite
Mudanças críticas só passam com validação automatizada e health satisfatório.

---

## 7.10 Fase 7 — Produção Controlada

### Objetivo
Colocar o IGTR no ar com segurança.

### O que deve ser feito
- deploy em ambiente externo;
- scheduler ativo;
- health e alerting ativos;
- relatórios operando;
- rollback procedure;
- canário quando aplicável;
- Production Readiness Report aprovado.

### Por que vem aqui
É a fase que materializa o objetivo de produção.

### Como será testado
- liveness;
- readiness;
- decisão sendo gerada em produção;
- Telegram funcionando;
- rollback readiness.

### Critério de aceite
Sistema operando em produção de forma controlada.

---

## 7.11 Fase 8 — Evolução Assistida e Expansão

### Objetivo
Expandir o sistema sem quebrar sua base.

### O que deve ser feito
- mais radares;
- mais setups;
- quality layer avançada;
- capital/risk layer mais sofisticada;
- intraday real;
- integração Cedro;
- front mobile;
- multiusuário;
- monetização.

### Por que fica depois
Porque primeiro o sistema precisa provar valor e estabilidade.

### Como será testado
- cada expansão passa pelo mesmo ciclo:
  - especificação,
  - desenvolvimento,
  - testes,
  - health,
  - readiness,
  - produção.

---

## 7.12 Ordem oficial de execução

1. Fundação  
2. Feature Layer  
3. Radar Engine  
4. Setup/Decision Engine  
5. Telegram/Operação Assistida  
6. Auditoria/Lineage  
7. Testes e Health  
8. Produção  
9. Evolução  

---

## 7.13 Uso do Antigravity no roadmap

### O que ele faz
- ajuda a codificar;
- ajuda a revisar;
- ajuda a refatorar;
- ajuda a documentar;
- ajuda a criar testes.

### O que ele não faz
- não substitui runtime;
- não substitui produção;
- não pula gates;
- não muda regra crítica sem trilha.

---

## 7.14 Riscos do projeto e mitigação

### Risco 1 — Overengineering
**Mitigação**
Fases progressivas e custo sistêmico controlado.

### Risco 2 — Arquitetura boa no papel e fraca em produção
**Mitigação**
Readiness gates, observabilidade e fase explícita de produção.

### Risco 3 — IA gerar mudança errada
**Mitigação**
ADRs, validation reports, regression baselines e change log.

### Risco 4 — Explosão de custo por dados/armazenamento
**Mitigação**
Retenção inteligente, fases e controle de escopo.

### Risco 5 — Regressão quantitativa silenciosa
**Mitigação**
Golden scenarios, replay, quant integrity report.

---

## 7.15 Critério de conclusão do IGTR

O IGTR só pode ser considerado concluído em sua primeira grande etapa quando:
- roda em produção;
- gera decisões úteis;
- é auditável ponta a ponta;
- passa por testes automatizados;
- possui health e readiness formais;
- pode evoluir sem quebrar;
- e consegue ser mantido com apoio de IA sem perder governança.

---

# CONCLUSÃO FINAL DO CONSELHO E DA DIRETORIA

Após revisão linha a linha sob os pontos de vista solicitados:
- cobertura do que foi planejado;
- robustez;
- escalabilidade;
- aderência ao objetivo;
- mitigação de erro de desenvolvimento;
- segurança para uso com Antigravity e outras ferramentas;

fica aprovado que este documento representa a versão final consolidada do blueprint do IGTR até a Seção 7, em nível suficiente para servir como base dos artefatos derivados e do início disciplinado de implementação.

## Artefatos derivados obrigatórios após este blueprint
1. Data Dictionary
2. Pipeline Catalog
3. Test Matrix
4. Production Readiness Checklist
5. Component Catalog
6. ADR Log
7. Runbook Operacional
8. Prompt Mestre do Antigravity
9. Prompt de QA e Auditoria
10. Prompt de Manutenção Assistida

---

# 8. CATÁLOGO OFICIAL DE ARTEFATOS DO PROJETO

## 8.1 Objetivo desta seção

Formalizar, dentro do próprio Master Blueprint, todos os artefatos obrigatórios do IGTR, sua função, prioridade, momento de geração e papel no ciclo de desenvolvimento, validação, produção e evolução.

Esta seção não substitui os artefatos derivados.  
Ela existe para garantir que:
- o projeto saiba exatamente quais documentos e catálogos precisa gerar;
- nenhuma peça crítica fique implícita;
- o Antigravity e outras ferramentas recebam contexto estruturado;
- a diretoria tenha visibilidade sobre dependências documentais.

---

## 8.2 Regra central

O Master Blueprint é o documento-mãe do projeto.

Ele:
- define a visão;
- define a arquitetura;
- define a governança;
- define o roadmap;
- e define também quais artefatos filhos obrigatórios precisam existir.

Os artefatos derivados:
- detalham;
- operacionalizam;
- testam;
- e tornam executável o que o Master Blueprint estabelece.

---

## 8.3 Classificação dos artefatos

Os artefatos do IGTR são classificados em 4 grupos:

1. Estruturais
2. Técnicos
3. Operacionais
4. Execução assistida por IA

---

## 8.4 Artefatos estruturais

### 8.4.1 Data Dictionary
**Objetivo**  
Descrever tabelas, campos, semântica, owners, retenção, regras de preenchimento e impactos.

**Por que existe**  
Sem ele, a Seção 6 fica conceitualmente forte, mas a implementação fica ambígua.

**Quando deve ser gerado**  
Imediatamente após o Master Blueprint.

**Prioridade**  
Crítica.

---

### 8.4.2 Pipeline Catalog
**Objetivo**  
Descrever, pipeline por pipeline:
- origem;
- transformação;
- destino;
- frequência;
- owner;
- testes;
- health checks.

**Por que existe**  
Para transformar a arquitetura em fluxo operacional implementável.

**Quando deve ser gerado**  
Logo após o Data Dictionary.

**Prioridade**  
Crítica.

---

### 8.4.3 Component Catalog
**Objetivo**  
Catalogar cada componente do sistema com:
- objetivo;
- owner;
- inputs;
- outputs;
- dependências;
- falhas esperadas;
- retries;
- docs associadas.

**Por que existe**  
Para reduzir erro de desenvolvimento e facilitar manutenção assistida por IA.

**Quando deve ser gerado**  
Após Data Dictionary e Pipeline Catalog.

**Prioridade**  
Alta.

---

### 8.4.4 ADR Log
**Objetivo**  
Registrar decisões arquiteturais relevantes.

**Por que existe**  
Para evitar reversões silenciosas e perda de racionalidade histórica.

**Quando deve ser gerado**  
Desde a Fase 0.

**Prioridade**  
Alta.

---

## 8.5 Artefatos técnicos

### 8.5.1 Test Matrix
**Objetivo**  
Mapear, por domínio e componente:
- quais testes existem;
- o que validam;
- qual severidade têm;
- quais gates impactam.

**Por que existe**  
Para garantir que “testado” signifique algo formal.

**Quando deve ser gerado**  
Após Pipeline Catalog.

**Prioridade**  
Crítica.

---

### 8.5.2 Production Readiness Checklist
**Objetivo**  
Consolidar tudo o que precisa estar verdadeiro para promover uma versão a produção.

**Por que existe**  
Para impedir promoção baseada em percepção subjetiva.

**Quando deve ser gerado**  
Após Test Matrix.

**Prioridade**  
Crítica.

---

### 8.5.3 Feature Catalog
**Objetivo**  
Detalhar cada feature além do nível do blueprint:
- fórmula;
- janela;
- unidade;
- uso;
- versões;
- cenários de teste.

**Por que existe**  
Para dar precisão à feature layer.

**Quando deve ser gerado**  
Após Data Dictionary inicial.

**Prioridade**  
Alta.

---

### 8.5.4 Radar Catalog
**Objetivo**  
Detalhar cada radar:
- objetivo;
- inputs;
- lógica;
- score;
- vetos;
- explicação;
- testes.

**Por que existe**  
Para transformar a Seção 4 em artefato executável de engenharia.

**Quando deve ser gerado**  
Após Feature Catalog.

**Prioridade**  
Alta.

---

### 8.5.5 Setup Catalog
**Objetivo**  
Descrever setups e versões:
- composição;
- pesos;
- limiares;
- vetos;
- execution mode;
- critérios de entrada e saída.

**Por que existe**  
Para operacionalizar a evolução dos setups.

**Quando deve ser gerado**  
Após Radar Catalog.

**Prioridade**  
Alta.

---

## 8.6 Artefatos operacionais

### 8.6.1 Runbook Operacional
**Objetivo**  
Definir como operar, pausar, recuperar, observar e escalar o sistema.

**Por que existe**  
Produção sem runbook vira dependência de memória informal.

**Quando deve ser gerado**  
Antes da entrada em produção.

**Prioridade**  
Alta.

---

### 8.6.2 Observability Plan
**Objetivo**  
Definir dashboards, métricas, alertas, thresholds e rotinas de resposta.

**Por que existe**  
Para tornar health e readiness acionáveis.

**Quando deve ser gerado**  
Antes da Fase 7.

**Prioridade**  
Alta.

---

### 8.6.3 Rollout / Rollback / Canary Plan
**Objetivo**  
Definir política de promoção segura.

**Por que existe**  
Para reduzir risco operacional.

**Quando deve ser gerado**  
Antes da entrada em produção.

**Prioridade**  
Alta.

---

### 8.6.4 Ownership Matrix
**Objetivo**  
Mapear componente, owner primário, owner secundário e aprovador.

**Por que existe**  
Para eliminar zonas cinzentas de responsabilidade.

**Quando deve ser gerado**  
Antes do início da implementação real.

**Prioridade**  
Alta.

---

## 8.7 Artefatos de execução assistida por IA

### 8.7.1 Prompt Mestre do Antigravity
**Objetivo**  
Traduzir o Master Blueprint para um prompt operacional de execução por fase.

**Por que existe**  
O Master Blueprint é amplo demais para ser consumido diretamente como única instrução.

**Quando deve ser gerado**  
Após os 4 artefatos prioritários.

**Prioridade**  
Alta.

---

### 8.7.2 Prompt de QA e Auditoria
**Objetivo**  
Orientar revisões técnicas e validações de implementação.

**Por que existe**  
Para padronizar auditorias assistidas por IA.

**Quando deve ser gerado**  
Após Test Matrix.

**Prioridade**  
Alta.

---

### 8.7.3 Prompt de Manutenção Assistida
**Objetivo**  
Guiar refatorações, correções e melhorias contínuas com segurança.

**Por que existe**  
Para permitir evolução sem perder governança.

**Quando deve ser gerado**  
Após entrada em produção inicial.

**Prioridade**  
Média.

---

## 8.8 Ordem oficial de geração dos artefatos

### Prioridade 1 — imediatamente após o Master Blueprint
1. Data Dictionary
2. Pipeline Catalog
3. Test Matrix
4. Production Readiness Checklist

### Prioridade 2 — para disciplinar a implementação
5. Component Catalog
6. ADR Log
7. Ownership Matrix
8. Feature Catalog

### Prioridade 3 — para detalhar a inteligência do sistema
9. Radar Catalog
10. Setup Catalog

### Prioridade 4 — para operação e evolução
11. Runbook Operacional
12. Observability Plan
13. Rollout / Rollback / Canary Plan

### Prioridade 5 — para execução assistida por IA
14. Prompt Mestre do Antigravity
15. Prompt de QA e Auditoria
16. Prompt de Manutenção Assistida

---

## 8.9 Primeiro passo oficial após este blueprint

O primeiro artefato derivado a ser gerado é o **Data Dictionary**.

### Justificativa do Conselho e da Diretoria
O Data Dictionary:
- destrava a modelagem real;
- reduz ambiguidade;
- ajuda a implementação do banco;
- ajuda a criação dos pipelines;
- ajuda a criação da Test Matrix;
- ajuda o Antigravity a trabalhar com contexto mais preciso.

---

## 8.10 Critério de aceite desta seção

Esta seção só é considerada correta se:
- listar todos os artefatos obrigatórios conhecidos até aqui;
- classificar prioridade e momento de geração;
- indicar o primeiro passo real após o blueprint;
- não remover nem contradizer seções anteriores.

---

# ADENDO INTEGRADO V5 — CONTROL PLANE, AMBIENTES, MUDANÇA VIA MOBILE E ORQUESTRAÇÃO DE IA

## Objetivo deste adendo

Este adendo existe para corrigir uma limitação identificada na revisão mais recente: a versão anterior ficou mais enxuta do que o desejado e condensou conceitos que, no contexto do IGTR, precisam permanecer detalhados.

Portanto, este adendo **não substitui** o conteúdo anterior do Master Blueprint.  
Ele o **expande** com os novos conceitos aprovados pelo Conselho e pela Diretoria:

- Control Plane & Change Management
- Setup-as-Configuration
- Report-as-Configuration
- Ambientes separados de homologação e produção
- Mobile-Governed Development and Release Workflow
- AI Orchestration Layer
- Model Routing / Fallback / Consensus
- Comercialização futura de setups e da plataforma

---

## 9. CONTROL PLANE & CHANGE MANAGEMENT

### 9.1 O que é o Control Plane

O Control Plane é a camada do IGTR responsável por permitir que o sistema seja:

- governado pelo mobile,
- evoluído sem mexer manualmente em código a cada ajuste simples,
- promovido com segurança entre homologação e produção,
- e controlado por uma combinação de usuário, diretoria, agentes e IA externa.

Ele existe acima do Core Engine e abaixo da camada de interação humana.

### 9.2 O que o Control Plane deve permitir

O usuário, pelo Telegram ou front mobile, deve conseguir:

- propor novos radares;
- propor alteração de pesos;
- propor alteração de limiares;
- propor mudanças de relatório;
- pedir novos blocos informacionais;
- pedir redesign de UX do relatório;
- pedir novos setups;
- pedir congelamento de setup;
- pedir publish em homologação;
- pedir promoção para produção;
- pedir rollback;
- consultar impacto, saúde e histórico de mudanças.

### 9.3 O que o Control Plane não pode fazer

O Control Plane não pode:
- alterar produção silenciosamente;
- ignorar testes;
- burlar validação;
- misturar homologação e produção;
- permitir que IA externa publique sozinha mudança crítica.

### 9.4 Componentes obrigatórios do Control Plane

O Control Plane deve conter, no mínimo:

1. Change Request Manager
2. Setup Configuration Manager
3. Report Template Manager
4. Approval Workflow Manager
5. Release Manager
6. Environment Manager
7. Rollback Manager
8. Agent Orchestrator
9. Mobile Control API

### 9.5 Processo ponta a ponta do Control Plane

1. Usuário propõe mudança via mobile
2. Sistema cria `change_request`
3. Diretoria/agentes classificam a mudança
4. Mudança é marcada como:
   - configuração segura
   - composição modular
   - engenharia nova
5. Se necessário, mudança vai para homologação
6. Testes e validações rodam
7. Diretoria emite parecer
8. Usuário aprova ou rejeita
9. Release manager promove ou bloqueia
10. Sistema registra tudo
11. Relatórios seguintes passam a refletir a nova versão aprovada

### 9.6 Papel da Diretoria no Control Plane

#### Diretor de Processos
Transforma intenção em processo formal.

#### Diretor Quant
Determina se a mudança altera lógica quantitativa real.

#### Diretor de Dados
Determina se o dado necessário já existe ou se precisa de nova fonte/feature.

#### Diretor de Produto
Determina impacto em relatório, experiência mobile e usabilidade.

#### Diretor de QA
Determina os testes mínimos para publicar.

#### Diretor de Infra
Determina política de homologação, deploy, rollback e risco operacional.

#### Diretor de IA
Determina qual modelo usar, se há consenso e se há fallback.

---

## 10. SETUP-AS-CONFIGURATION

### 10.1 Conceito

Sempre que possível, setup deve ser tratado como configuração versionada, não como código rígido.

### 10.2 O que deve ser configurável

Sem mudança de código, o sistema deve poder mudar:

- pesos de radar;
- score mínimo;
- vetos simples;
- frequência;
- universo;
- filtros de liquidez;
- modos de risco;
- composição de ranking;
- campos do trade box.

### 10.3 O que pode exigir engenharia

Mudanças como estas continuam sendo tratadas como desenvolvimento:

- nova feature complexa;
- radar novo com cálculo novo;
- provider novo;
- classe de ativo nova;
- lógica nova de microestrutura;
- novo regime de risco/capital.

### 10.4 Benefício arquitetural

Setup-as-Configuration permite:
- velocidade;
- governança;
- mudança via mobile;
- homologação mais rápida;
- comercialização futura de setups sem expor o core inteiro.

---

## 11. REPORT-AS-CONFIGURATION

### 11.1 Conceito

Relatórios devem ser templateáveis, versionáveis e governáveis.

### 11.2 O que deve ser configurável

O sistema deve permitir mudar, via configuração:
- blocos exibidos;
- ordem dos blocos;
- destaques;
- campos do ranking;
- score drivers;
- rationale;
- estrutura executiva;
- chamadas de ação;
- labels e tags.

### 11.3 O que isso resolve

Permite:
- adaptar relatório ao momento operacional;
- criar versões por estratégia;
- criar versões por mercado;
- criar versões futuras para distribuição comercial;
- ajustar UX sem reescrever motor.

### 11.4 Como deve funcionar

1. usuário pede ajuste de relatório;
2. change request é criado;
3. template novo é gerado/versionado;
4. homologação valida renderização e consistência;
5. usuário aprova;
6. novo template passa a ser usado nos relatórios seguintes.

---

## 12. AMBIENTES: HOMOLOGAÇÃO E PRODUÇÃO

### 12.1 Regra central

O IGTR deve ter ambientes distintos:
- `hml`
- `prod`

### 12.2 Ambiente de Homologação

Serve para:
- testar mudanças;
- comparar versões;
- validar novos radares;
- validar novos templates;
- testar pipelines;
- aprovar publish antes da promoção.

### 12.3 Ambiente de Produção

Serve para:
- gerar recomendações reais;
- operar com estabilidade;
- registrar histórico real;
- entregar relatórios confiáveis.

### 12.4 Regra de isolamento

Mudança em `hml` não pode afetar `prod` sem promoção explícita.

### 12.5 Política de promoção

Toda promoção relevante deve ter:
- release request;
- validation report;
- readiness gate;
- aprovação;
- rollback path.

---

## 13. MOBILE-GOVERNED DEVELOPMENT AND RELEASE WORKFLOW

### 13.1 Visão

O usuário deve conseguir, pelo Telegram ou front mobile, governar a evolução do sistema.

### 13.2 O que isso inclui

- propor mudança;
- pedir diagnóstico;
- discutir com diretoria/agentes;
- ver impacto esperado;
- ver risco;
- ver custo;
- aprovar ida para homologação;
- aprovar promoção para produção;
- pedir rollback;
- pausar setup;
- congelar ambiente.

### 13.3 O que não inclui

Mobile não deve ser editor direto de código em produção.

### 13.4 Fluxo oficial

1. proposta
2. classificação
3. parecer da diretoria/agentes
4. homologação
5. testes
6. reports
7. aprovação
8. promoção
9. observação pós-publish
10. rollback se necessário

---

## 14. AI ORCHESTRATION LAYER

### 14.1 Objetivo

Permitir uso de múltiplas IAs por API, de forma controlada, econômica e auditável.

### 14.2 Casos de uso esperados

- geração de código
- revisão de código
- revisão de arquitetura
- geração de testes
- revisão de documentação
- geração de resumos de mudança
- parecer sobre impacto
- apoio à criação de novo radar
- apoio ao redesenho de relatório

### 14.3 Modelos previstos

A arquitetura deve estar pronta para integrar modelos como:
- GPT
- Gemini
- Kimi
- e outros futuros, por API

### 14.4 Política de roteamento

O sistema deve poder escolher modelo por:
- tipo de tarefa
- custo
- latência
- disponibilidade
- qualidade histórica

### 14.5 Política de fallback

Se o modelo principal falhar ou ficar caro/indisponível:
- usa o modelo secundário;
- registra evento;
- reclassifica risco quando aplicável.

### 14.6 Política de consenso

Para mudanças críticas:
- dois modelos podem opinar;
- diretoria/agente interno consolida;
- mudança não avança apenas por um parecer automático.

### 14.7 Guardrails obrigatórios

- IA nunca publica sozinha em produção
- IA nunca altera lógica crítica sem trilha
- uso de IA deve ficar registrado
- roteamento deve ser auditável

---

## 15. COMERCIALIZAÇÃO FUTURA DE SETUPS E DA PLATAFORMA

### 15.1 O que isso significa para a arquitetura

A arquitetura precisa separar:
- o motor do IGTR
- os setups
- a distribuição de setups
- os relatórios
- os canais de entrega
- os ambientes
- os escopos de visibilidade

### 15.2 Estágios de monetização previstos

#### Estágio 1
Uso pessoal

#### Estágio 2
Venda de setups / sinais / relatórios

#### Estágio 3
Venda da plataforma / programa / assinatura

### 15.3 Implicação técnica

O sistema precisa estar pronto para:
- distribution scopes
- tiers de produto
- setup catalog comercial
- templates de relatório comercializáveis
- eventual multi-tenant futuro

---

## 16. AJUSTES REQUERIDOS NOS ARTEFATOS DERIVADOS

Com esta revisão, os seguintes artefatos precisam refletir explicitamente:
- Data Dictionary
- Pipeline Catalog
- Test Matrix
- Production Readiness Checklist
- PRDs de Fase
- Component Catalog
- Runbook Operacional
- Prompt Mestre do Antigravity

### Ponto do Diretor de Processos
Nenhum destes artefatos pode ficar genérico.  
Cada um deve explicar:
- o que será feito;
- por que;
- como funciona;
- como é testado;
- como é monitorado;
- onde se encaixa na arquitetura.

---

## 17. CRITÉRIO DE ACEITE DESTE ADENDO

Este adendo só é considerado incorporado corretamente se:
- não remover nada relevante da versão anterior;
- ampliar e não resumir indevidamente;
- refletir control plane, mobile-governed workflow e IA externa de modo explícito;
- guiar a revisão dos artefatos derivados.
