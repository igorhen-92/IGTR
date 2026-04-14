# Blueprint Universal Definitivo e Expandido — Ecossistema Modular de Bibliotecas para Trading

## 1. Objetivo deste blueprint

Este documento consolida, de forma **universal, completa, detalhada e neutra em relação a projeto**, a arquitetura de um ecossistema modular de bibliotecas para trading.

Ele reúne o que foi alinhado sobre:

- papéis e fronteiras de cada biblioteca;
- ordem lógica de funcionamento;
- responsabilidades, inputs, outputs e não-responsabilidades;
- oportunidades de refinamento incorporadas;
- mitigação das fragilidades identificadas;
- distinção entre núcleo obrigatório, camada complementar e camada avançada;
- separação entre arquitetura universal e perfis de implementação por projeto;
- disciplina de evidência, teste da evidência, validação e publicação.

Este blueprint foi desenhado para poder ser usado em:

- day trade;
- swing trade;
- position trade;
- mercados locais ou globais;
- ações, índices, futuros e outros ativos líquidos;
- projetos com ou sem plataforma gráfica;
- projetos com ou sem laboratório externo;
- projetos com ou sem orquestração externa.

Este blueprint **não pressupõe** um projeto específico.  
TAIS, IGTR, TradingView, Make, Antigravity ou qualquer outro ambiente entram apenas como **profiles de implementação**, nunca como fundamento do desenho universal.

---

## 2. Princípios estruturais congelados

### 2.1. Separação de responsabilidades
Cada biblioteca deve ter um papel claro, delimitado e auditável.  
Nenhuma biblioteca deve absorver funções centrais de outra.

### 2.2. Uma fonte principal de verdade por função
O sistema deve evitar duplicação conceitual. Em especial:

- oportunidade estrutural → `SinaisPro`
- contexto do ambiente → `MacroContextoPro`, `ContextoGrupoPro`, `ContextoPro`
- qualidade esperada do trade → `QualidadePro`
- decisão operacional → `AvaliacaoPro`
- orçamento de risco → `PoliticaRiscoPro`
- estrutura operacional do trade → `PoliticaParametrosPro`
- estado operacional vivo → `ExecucaoPro`
- manutenção e encerramento → `SaidasPro`
- memória persistente, evidência e rastreabilidade → `RegistrosPro`

### 2.3. Pesquisa fora, execução dentro
A camada de execução não deve ser contaminada por experimentação irreproduzível.  
Pesquisa, calibração, ablação, robustez e overfit acontecem fora da execução operacional.

### 2.4. Qualidade não pode ser apenas um corte
A camada de qualidade precisa separar:
- trade bom,
- trade mediano,
- trade ruim,

e não apenas reduzir volume de trades.

### 2.5. A saída deve preservar edge
A camada de saída não pode depender apenas de preço, ATR, stop ou MFE.  
Ela deve considerar:
- qualidade atual,
- deterioração do edge,
- contexto atual,
- estado do trade,
- política estrutural do trade.

### 2.6. Toda mudança exige hipótese e evidência
Toda evolução, em qualquer projeto, deve ter:
1. hipótese;
2. implementação;
3. evidência;
4. teste da evidência;
5. validação;
6. decisão;
7. rastreabilidade.

### 2.7. Core + Adapters + Profiles + Labs
A arquitetura se divide em quatro blocos lógicos:

- **Core** → bibliotecas universais de sinal, contexto, qualidade, decisão, risco, parâmetros, execução, saída e registros.
- **Adapters** → adaptação por mercado, região, microestrutura e ambiente.
- **Profiles** → adaptação por horizonte, estilo operacional e doutrina da estratégia.
- **Labs** → pesquisa, robustez, overfit, ablação, atribuição, validação e publicação.

### 2.8. Blueprint universal, implementação local
O blueprint é universal.  
Projetos concretos o implementam por meio de perfis, adapters, restrições e integrações específicas.

### 2.9. Dashboard é parte do sistema
Dashboard não é só visualização.  
Ele deve gerar:
- KPIs,
- ranking,
- diagnósticos,
- comparações,
- backlog,
- pareceres,
- recomendações de ação.

### 2.10. Complexidade deve ser controlada
Toda biblioteca deve explicitar:

- **núcleo obrigatório**
- **camada complementar**
- **camada avançada**

O sistema não deve nascer “com tudo ligado” sem prova incremental.

### 2.11. O sistema deve ser auditável por narrativa, não só por números
Cada decisão relevante deve poder ser recontada em linguagem semântica curta e verificável.

### 2.12. O sistema deve ser neutro a projeto, mas sensível a mercado e perfil
O blueprint não pode nascer acoplado a um projeto, mas precisa ser:
- **market-aware**
- **profile-aware**

---

## 3. Glossário semântico oficial

Este glossário deve existir formalmente no ecossistema, em documentação, registros e dashboards.

### 3.1. Trade bom
Trade com combinação favorável de:
- qualidade estrutural do sinal,
- alinhamento contextual,
- continuidade,
- fragilidade controlada,
- assimetria,
- execução plausível,
- consistência com o cenário e com o tipo de trade.

### 3.2. Trade ruim
Trade com:
- baixa qualidade estrutural,
- contexto desfavorável,
- fragilidade elevada,
- baixa continuidade,
- assimetria ruim,
- execução ruim,
- ou conflito forte entre fatores.

### 3.3. Fragilidade
Probabilidade de o trade perder validade cedo, falhar rapidamente ou deteriorar antes de entregar o movimento esperado.

### 3.4. Continuidade
Probabilidade de o movimento esperado continuar a se desenvolver.

### 3.5. Runner
Trade com potencial e permissão de capturar movimento mais longo, além do objetivo básico.

### 3.6. Edge previsto
Vantagem esperada inferida por sinal, contexto, qualidade e decisão.

### 3.7. Edge realizado
Resultado efetivamente observado no trade.

### 3.8. Edge preservado
Parcela do edge previsto que o sistema conseguiu reter.

### 3.9. Edge destruído
Parcela do edge previsto perdida por execução, estrutura, gestão, saída ou deterioração do ambiente.

### 3.10. Robustez
Capacidade do sistema se manter estável diante de variações plausíveis de:
- janela,
- regime,
- custo,
- ativo,
- parâmetro,
- distribuição temporal.

### 3.11. Overfit / sobreajuste
Dependência excessiva de:
- histórico específico,
- parâmetros finos,
- poucos trades,
- poucos regimes,
- poucos ativos,
- poucos vencedores extremos.

### 3.12. Conflito
Quando fatores relevantes apontam em direções opostas e reduzem a convicção operacional.

### 3.13. Convicção
Força da confiança da decisão.

### 3.14. Preservação
Capacidade de proteger valor já conquistado sem destruir indevidamente a capacidade de continuação.

### 3.15. Captura
Capacidade de deixar o trade desenvolver parte relevante do movimento.

### 3.16. Trade ainda merece existir
Pergunta central da manutenção: o trade ainda tem qualidade suficiente para permanecer aberto?

---

## 4. Arquitetura geral do ecossistema

## 4.1. Fluxo lógico principal

```text
AdaptadorMercadoPro
        ↓
PerfilEstrategiaPro
        ↓
SinaisPro
        ↓
MacroContextoPro
        ↓
ContextoGrupoPro
        ↓
ContextoPro
        ↓
QualidadePro
        ↓
AvaliacaoPro
        ↓
PoliticaRiscoPro
        ↓
PoliticaParametrosPro
        ↓
ExecucaoPro
        ↓
SaidasPro
        ↓
RegistrosPro
        ↓
RobustezPro / OverfitPro / AblationPro / PesquisaPro / AtribuicaoPro / ValidPoliticaPro
        ↓
RegistroSetupsPro / PoliticaMetricasPro / PoliticaPublicacaoPro / PublicacaoPro
```

## 4.2. Leitura didática do fluxo

### AdaptadorMercadoPro
Responde:
> Em que ambiente de mercado o sistema está operando?

### PerfilEstrategiaPro
Responde:
> Que tipo de estratégia está sendo executada?

### SinaisPro
Responde:
> Que oportunidade estrutural apareceu?

### MacroContextoPro
Responde:
> O ambiente macro ajuda ou atrapalha?

### ContextoGrupoPro
Responde:
> O grupo/setor ajuda ou atrapalha?

### ContextoPro
Responde:
> Como está o ambiente completo do trade?

### QualidadePro
Responde:
> Dado esse sinal e esse ambiente, quão bom é esse trade?

### AvaliacaoPro
Responde:
> Esse trade deve entrar? Em que modo? Com quanta convicção?

### PoliticaRiscoPro
Responde:
> Quanto risco esse trade merece?

### PoliticaParametrosPro
Responde:
> Como esse trade deve ser estruturado?

### ExecucaoPro
Responde:
> Como esse trade é mantido operacionalmente como objeto vivo?

### SaidasPro
Responde:
> Como esse trade deve ser protegido, mantido e encerrado?

### RegistrosPro
Responde:
> Como preservar a memória, a evidência e a rastreabilidade desse ciclo?

### Labs
Respondem:
> Isso é robusto, generalizável, atribuído corretamente e validável?

### Catálogo e publicação
Respondem:
> O que existe, em que estado está, o que pode ser promovido e como fazer rollback?

---

## 5. Core do sistema — descrição completa

# 5.1. SinaisPro

## Papel
Detectar, classificar e estruturar sinais de oportunidade.

## Missão
Responder:
> Que oportunidade estrutural apareceu no mercado?

## Faz
- detectar todos os sinais existentes;
- preservar todos os sinais atuais;
- organizá-los em taxonomia;
- devolver família, intenção, timing e qualidade estrutural do trigger.

## Não faz
- contexto;
- qualidade global do trade;
- decisão de entrada;
- sizing;
- política de saída.

## Taxonomia esperada
Os sinais devem ser agrupados em famílias, por exemplo:
- continuação de tendência;
- breakout / expansão;
- mean reversion;
- retest / confirmação;
- reversão estrutural;
- sessão / evento.

## Outputs oficiais
- `sinalMetodo`
- `sinalFamilia`
- `sinalVariante`
- `sinalIntencao`
- `qualidadeEstruturalEntrada`
- `clarezaDoGatilho`
- `plausibilidadeDoStop`
- `riscoDeChase`
- `riscoDeDistorcao`
- `riscoDeEsticamento`
- `classeDeTimingDaEntrada`
- `qualidadeEstruturalDoStop`
- `qualidadeEstruturalDoRR`

## Núcleo obrigatório
- identificação do sinal
- família
- intenção
- timing
- qualidade estrutural

## Complementar
- variante mais granular
- qualidade estrutural do RR

## Avançado
- taxonomia microestrutural mais profunda
- classificação de gatilhos complexos por sessão/ambiente

## Fragilidades mitigadas
- sinais soltos e não taxonomizados
- mistura de trigger com qualidade final
- excesso de responsabilidade na camada de entrada

## Oportunidades incorporadas
- preservar todos os sinais existentes
- reorganizar sem eliminar
- tornar a camada reutilizável para day, swing e outros mercados

---

# 5.2. MacroContextoPro

## Papel
Ler o ambiente macro e cross-asset relevante ao trade.

## Missão
Responder:
> O contexto macro está alinhado, neutro ou contra o trade?

## Faz
- ler benchmark local e global;
- ler dólar, juros, commodities e stress proxies;
- transformar isso em estados operacionais.

## Não faz
- score do trade;
- decisão de entrada;
- decisão de risco;
- saída.

## Outputs oficiais
- `macroRiskState`
- `commodityState`
- `indexState`
- `dollarState`
- `ratesState`
- `macroAlignment`
- `correlationSupport`

## Núcleo obrigatório
- estado macro principal
- alinhamento macro
- suporte correlacional

## Complementar
- transições de macro regime
- leitura de mudança de estado

## Avançado
- confidence do estado macro
- leitura expandida de stress e cross-asset

## Fragilidades mitigadas
- sistema nascer com viés excessivamente local;
- tratar contexto macro como narrativa subjetiva;
- dependência de macro demais em ativos onde não faz sentido.

## Oportunidades incorporadas
- usar poucos estados bons;
- usar mudança de estado mais do que nível bruto;
- transformar macro em algo acionável.

---

# 5.3. ContextoGrupoPro

## Papel
Ler setor, grupo, cluster e força relativa.

## Missão
Responder:
> O ativo está no grupo certo e na posição certa dentro do grupo?

## Faz
- medir força do grupo;
- medir momentum e tendência do grupo;
- medir força relativa do ativo vs grupo;
- identificar liderança ou atraso.

## Outputs oficiais
- `groupStrength`
- `groupMomentum`
- `groupTrend`
- `assetVsGroupStrength`
- `assetLeaderState`
- `assetGroupAlignment`

## Núcleo obrigatório
- força do grupo
- ativo vs grupo
- liderança relativa

## Complementar
- dispersão do grupo
- coesão do grupo
- diferenciação entre grupo forte coeso e grupo forte disperso

## Avançado
- grupos temáticos complexos
- relações intersetoriais dinâmicas

## Fragilidades mitigadas
- tratar setor/grupo como mero filtro simples;
- não diferenciar líder de seguidor;
- ignorar o ecossistema do ativo.

## Oportunidades incorporadas
- tornar essa camada uma das principais fontes de edge novo;
- distinguir “ativo bonito no gráfico” de “ativo bem posicionado no ecossistema certo”.

---

# 5.4. ContextoPro

## Papel
Consolidar o ambiente completo do trade em estados semânticos.

## Missão
Responder:
> Em que ambiente esse trade está acontecendo?

## Faz
- consolidar leitura local;
- consolidar leitura multi-timeframe;
- combinar macro e grupo;
- gerar estados de regime, fragilidade, continuidade, runner e execução.

## Não faz
- score final;
- decisão;
- sizing;
- saída.

## Outputs oficiais
- `trendState`
- `volatilityState`
- `liquidityState`
- `momentumState`
- `structureState`
- `localRegime`
- `higherRegime`
- `macroRegime`
- `mtfAlignment`
- `fragilityState`
- `continuationState`
- `runnerPotential`
- `executionDifficulty`
- `tradeContextClass`

## Núcleo obrigatório
- estados base
- regimes
- alinhamento multi-timeframe
- fragilidade
- continuidade
- classe contextual

## Complementar
- confidence do estado
- session/day type
- nuance local de ambiente

## Avançado
- camada comportamental mais profunda
- estados derivados sofisticados

## Fragilidades mitigadas
- contexto apenas como coleção de variáveis;
- falta de semântica;
- ausência de leitura de alinhamento;
- redundância entre variáveis não interpretadas.

## Oportunidades incorporadas
- contexto como engine de interpretação;
- capacidade de distinguir melhor trade bom de ruim antes do score.

---

# 5.5. QualidadePro

## Papel
Transformar sinal + contexto em qualidade esperada do trade.

## Missão
Responder:
> Dado o sinal e o ambiente, quão bom é esse trade?

## Faz
- medir qualidade global;
- medir continuidade;
- medir fragilidade;
- medir execução;
- medir alinhamento;
- medir estabilidade, assimetria, compatibilidade com cenário e consistência entre entrada e contexto;
- operar na entrada e na manutenção.

## Não faz
- decisão final;
- orçamento de risco;
- estrutura do trade;
- saída final.

## Pacote de entrada
- `qualityScore`
- `continuationScore`
- `fragilityScore`
- `executionScore`
- `alignmentScore`
- `managementClass`
- `qualityStabilityScore`
- `asymmetryScore`
- `qualityCompression`
- `scenarioFitScore`
- `entryContextConsistency`
- `stateConfidence`

## Pacote de manutenção
- `currentQualityScore`
- `currentContinuationScore`
- `currentFragilityScore`
- `currentAlignmentScore`
- `edgeDecayScore`
- `maintenanceDeltaScore`
- `currentScenarioFitScore`
- `currentStateConfidence`

## Núcleo obrigatório
- `qualityScore`
- `continuationScore`
- `fragilityScore`
- `executionScore`
- `alignmentScore`
- `managementClass`
- `maintenanceDeltaScore`
- `entryContextConsistency`
- `scenarioFitScore`

## Complementar
- `qualityStabilityScore`
- `asymmetryScore`
- `stateConfidence`

## Avançado
- `qualityCompression`

## Fragilidades mitigadas
- score servindo só para reduzir volume;
- score sem poder discriminatório real;
- redundância entre contexto e score;
- falta de suporte à manutenção do trade.

## Oportunidades incorporadas
- packs de entrada e manutenção;
- score como linguagem unificada de qualidade;
- leitura de edge decay;
- leitura de estabilidade, assimetria e consistência.

---

# 5.6. AvaliacaoPro

## Papel
Transformar qualidade em decisão operacional.

## Missão
Responder:
> Esse trade deve entrar? Em que classe? Com quanta convicção? Sob quanto conflito?

## Faz
- decidir se entra;
- classificar decisão;
- produzir intenção de risco;
- indicar se é runner, padrão, defensivo ou reduzido;
- explicar motivos.

## Não faz
- recalcular qualidade;
- alocar risco final;
- definir parâmetros;
- executar;
- sair.

## Outputs oficiais
- `allowTrade`
- `tradeMode`
- `qualityBand`
- `runnerEligible`
- `defensiveMode`
- `riskIntent`
- `evaluationReasonPrimary`
- `evaluationReasonSecondary`
- `decisionConfidence`
- `decisionConflictScore`
- `approvalMargin`
- `decisionClass`
- `rejectReasonPack`
- `escalationFlag`

## Núcleo obrigatório
- decisão de entrada
- modo operacional
- faixa de qualidade
- intenção de risco
- confiança
- conflito
- margem
- motivos

## Complementar
- `decisionClass`
- `rejectReasonPack`

## Avançado
- `escalationFlag`

## Fragilidades mitigadas
- gate binário demais;
- thresholds duros demais;
- sobreposição com QualidadePro.

## Oportunidades incorporadas
- confiança da decisão;
- conflito;
- margem de aprovação;
- classe formal da decisão;
- pacote estruturado de rejeição.

---

# 5.7. PoliticaRiscoPro

## Papel
Transformar qualidade, contexto e avaliação em orçamento de risco.

## Missão
Responder:
> Quanto risco esse trade merece receber?

## Faz
- orçamento de risco;
- caps;
- classe de risco;
- modo de sizing;
- permissões especiais associadas ao risco.

## Não faz
- parâmetros operacionais do trade;
- score;
- saída.

## Outputs oficiais
- `riskBudget`
- `riskBudgetPct`
- `riskClass`
- `sizeMode`
- `hardCapTrade`
- `hardCapSession`
- `hardCapDay`
- `exposureCap`
- `runnerRiskPermission`
- `riskReasonPrimary`
- `riskReasonSecondary`
- `riskFragilityAdjustment`
- `riskStabilityAdjustment`
- `riskAsymmetryAdjustment`
- `riskConfidence`
- `capitalPreservationMode`
- `riskCompressionFlag`

## Núcleo obrigatório
- orçamento
- classe
- caps
- ajustes por fragilidade / estabilidade / assimetria

## Complementar
- `riskConfidence`

## Avançado
- `capitalPreservationMode`
- `riskCompressionFlag`

## Fragilidades mitigadas
- tratar todos os trades iguais;
- responder demais ao score bruto;
- duplicar o papel da AvaliacaoPro.

## Oportunidades incorporadas
- risco sensível a estabilidade, assimetria, fragilidade e convicção;
- uso do risco como alocação de capital inteligente, não simples tamanho fixo.

---

# 5.8. PoliticaParametrosPro

## Papel
Estruturar o trade operacionalmente.

## Missão
Responder:
> Com quais parâmetros esse trade será montado?

## Faz
- definir stop, targets, breakeven, trail, runner policy, proteção e sensitivities;
- adaptar tudo isso ao perfil, mercado, contexto, qualidade e intenção de risco.

## Não faz
- orçamento de risco;
- decisão semântica de saída em tempo real;
- execução.

## Outputs oficiais
- `stopAtrMultEfetivo`
- `tp1REfetivo`
- `tp2REfetivo`
- `tp1PctEfetivo`
- `beAfterTp1Efetivo`
- `beBufferEfetivo`
- `trailAtrMultEfetivo`
- `trailMinMfeREfetivo`
- `ctxSensitivityEfetiva`
- `lbSensitivityEfetiva`
- `runnerPolicy`
- `protectionUrgency`
- `parameterAdaptationReasonPack`
- `parameterConfidence`
- `runnerStructureScore`
- `parameterStabilityProfile`

## Núcleo obrigatório
- stop
- targets
- trail
- proteção
- sensitivity
- policy de runner
- razões da adaptação

## Complementar
- `parameterConfidence`
- `runnerStructureScore`

## Avançado
- `parameterStabilityProfile`

## Fragilidades mitigadas
- parâmetros estáticos demais;
- sobreposição com risco;
- sobreposição com saída;
- alto risco de sobreajuste por excesso de exceções.

## Oportunidades incorporadas
- estrutura operacional adaptada ao tipo de trade;
- runner e defesa modulados sem invadir a saída.

---

# 5.9. ExecucaoPro

## Papel
Ser a state machine operacional do trade.

## Missão
Responder:
> Como o trade é mantido operacionalmente vivo no sistema?

## Faz
- criar o objeto trade;
- manter estado vivo;
- aplicar mudanças operacionais;
- marcar parciais, runners, proteção, fechamento e transições.

## Não faz
- decidir semântica da saída;
- score;
- risco;
- memória analítica consolidada.

## Outputs oficiais
- `tradeId`
- `tradeState`
- `positionState`
- `tradeLifecycleStage`
- `qtyInitial`
- `qtyRemaining`
- `entryTime`
- `entryPrice`
- `exitTime`
- `exitPrice`
- `stopAtual`
- `targetAtual`
- `tp1Done`
- `partialDone`
- `beArmed`
- `trailArmed`
- `runnerActive`
- `barsInTrade`
- `timeInTrade`
- `executionStatus`
- `stateTransitionCode`
- `transitionReasonPack`
- `tp1Time`
- `beArmedTime`
- `trailArmedTime`
- `runnerInvalidatedTime`
- `forceExitPendingTime`
- `positionIntegrityFlag`
- `OperationalEventLog`
- `executionHealth`
- `stateConsistencyScore`
- `timeState`

## Modelos obrigatórios
- `TradeStateModel`
- `StateTransitionModel`

## Fragilidades mitigadas
- sobreposição com saída;
- sobreposição com registros;
- máquina de estado frouxa.

## Oportunidades incorporadas
- timestamps operacionais completos;
- integridade de posição;
- log operacional mínimo;
- estados e transições explícitos.

---

# 5.10. SaidasPro

## Papel
Decidir manutenção, proteção e encerramento do trade.

## Missão
Responder:
> Esse trade ainda merece continuar existindo? Como protegê-lo? Quando encerrá-lo?

## Faz
- usar estado vivo, qualidade atual, contexto atual e estrutura-base;
- aplicar manutenção semântica;
- decidir proteção, realização, invalidação e saídas forçadas;
- priorizar gatilhos;
- preservar edge.

## Não faz
- manter estado operacional completo;
- recalcular score ou risco do zero.

## Outputs oficiais
- `exitPlan`
- `eventCode`
- `closeTag`
- `updatedStop`
- `updatedTargets`
- `flags`
- `reasonPrimary`
- `reasonSecondary`
- `runnerStillValid`
- `protectionEscalation`
- `edgePreservationScore`
- `exitUrgency`
- `tradeSurvivalScore`
- `exitMode`
- `exitConfidence`
- `exitConflictScore`
- `protectionEfficiencyScore`
- `exitRegretScore`

## Modelos obrigatórios
- `ExitPriorityModel`
- `ExitStateModel`

## Hierarquia oficial de saídas
### Realização
- TP1
- TP2

### Proteção
- BE
- TRAIL
- LOCK

### Invalidação
- CTX
- LB

### Forçadas
- EOD
- REV
- FRC
- KILL

## Núcleo obrigatório
- plano
- evento
- motivo
- runner validity
- preservação de edge
- urgência
- modo

## Complementar
- `exitConfidence`
- `exitConflictScore`
- `protectionEfficiencyScore`

## Avançado
- `exitRegretScore`

## Fragilidades mitigadas
- saída puramente mecânica;
- competição caótica entre gatilhos;
- excesso de gatilhos independentes;
- mistura com execução;
- mistura com política de parâmetros.

## Oportunidades incorporadas
- `tradeSurvivalScore`
- `edgePreservationScore`
- `exitMode`
- `ExitPriorityModel`
- `ExitStateModel`
- proteção progressiva
- separação entre captura e preservação

---

# 5.11. RegistrosPro

## Papel
Preservar memória estruturada, evidência e rastreabilidade do ecossistema.

## Missão
Responder:
> O que foi visto, concluído, decidido, executado e observado? O que isso prova?

## Faz
- registrar payloads de ação;
- registrar tese do trade;
- registrar ciclo e transições;
- registrar resultado final;
- registrar previsto vs realizado;
- registrar linhagem;
- registrar integridade e completude.

## Não faz
- decidir;
- manter o estado vivo;
- analisar robustez;
- substituir labs.

## Subcamadas internas obrigatórias
- `RegistroAcao`
- `RegistroDecisao`
- `RegistroCiclo`
- `RegistroResultado`

## Estruturas obrigatórias
- `schemaVersion`
- `recordModelVersion`
- `libraryBundleVersion`
- `ValidationTrace`
- `DecisionNarrative`
- `DataCompletenessScore`
- `DataIntegrityFlag`
- `SourceConsistencyFlag`
- `EvidencePack`
- `ChangeImpactTrace`
- `LineageModel`
- `CauseOfOutcomeModel`
- `ReplayPack`
- `DecisionDeltaPack`
- `LibraryInfluencePack`
- `OperationalVsAnalyticalGap`

## Núcleo obrigatório
- versionamento
- ação
- decisão
- ciclo
- resultado
- completude
- integridade
- consistência de origem
- narrativa
- validation trace

## Complementar
- evidence pack
- change impact
- replay

## Avançado
- influência por biblioteca
- gap operacional vs analítico

## Fragilidades mitigadas
- virar “caixa de tudo”;
- sobreposição com execução;
- sobreposição com dashboard;
- schema instável demais;
- baixa qualidade de dado.

## Oportunidades incorporadas
- snapshot + event log;
- evidence model;
- lineage model;
- cause of outcome;
- narrative layer;
- quality controls de dados.

---

## 6. Adapters e profiles — descrição completa

# 6.1. AdaptadorMercadoPro

## Papel
Adaptar o ecossistema ao mercado, região, classe de ativo e ambiente estrutural.

## Missão
Responder:
> Em que mercado estamos, com que restrições, proxies, sessões e comportamento estrutural?

## Faz
- timezone;
- sessões;
- calendário;
- overnight policy;
- tick, lote, custo, liquidez;
- benchmark, macro e group proxies;
- classificar comportamento típico do mercado;
- classificar ambiente de execução.

## Outputs oficiais
- `marketId`
- `regionId`
- `timezoneId`
- `sessionModel`
- `calendarModel`
- `overnightPolicy`
- `tickModel`
- `lotModel`
- `costModel`
- `liquidityProfile`
- `marketOpenCloseProfile`
- `benchmarkProxyPack`
- `macroProxyPack`
- `groupProxyPack`
- `gapRelevanceProfile`
- `executionVenueProfile`
- `holidayImpactProfile`
- `marketMicrostructureClass`
- `MarketConstraintPack`
- `ProxyReliabilityScore`
- `ExecutionEnvironmentClass`
- `MarketBehaviorPack`

## Núcleo obrigatório
- sessões
- timezone
- calendário
- overnight
- proxies principais
- custo/liquidez
- constraints do mercado

## Complementar
- confiabilidade dos proxies
- perfis de gap
- perfis de comportamento de abertura e fechamento

## Avançado
- classes sofisticadas de ambiente de execução e microestrutura

## Fragilidades mitigadas
- carregar viés de um mercado para outro;
- usar proxies ruins sem saber;
- hardcode de horário e estrutura de sessão.

## Oportunidades incorporadas
- market constraints explícitos;
- proxy reliability;
- execution environment class;
- behavior pack de mercado.

---

# 6.2. PerfilEstrategiaPro

## Papel
Definir o perfil operacional da estratégia.

## Missão
Responder:
> Que tipo de estratégia está sendo executada e quais políticas globais devem guiá-la?

## Faz
- definir horizonte;
- definir estilo de sinal;
- definir estilo de risco;
- definir estilo de saída;
- definir viés de proteção, runner, overnight, validação e pesquisa.

## Outputs oficiais
- `strategyProfileId`
- `strategyHorizonClass`
- `signalStyleClass`
- `riskStyleClass`
- `exitStyleClass`
- `runnerPreference`
- `overnightPreference`
- `protectionBias`
- `parameterAdaptationBias`
- `metricsPriorityPack`
- `researchPriorityPack`
- `validationBias`
- `complexityTolerance`
- `tradeFrequencyBias`
- `StrategyDoctrinePack`

## Núcleo obrigatório
- horizonte
- estilo do sinal
- estilo de risco
- estilo de saída
- prioridade de métricas

## Complementar
- viés de pesquisa
- viés de validação
- tolerância à complexidade

## Avançado
- doutrina expandida por família e regime

## Fragilidades mitigadas
- tratar day e swing como a mesma coisa;
- sobreposição com risco e parâmetros;
- explosão de perfis.

## Oportunidades incorporadas
- poucos perfis oficiais;
- doctrine pack;
- métricas e validações sensíveis ao tipo de estratégia.

---

## 7. Labs, validação e governança — descrição completa

# 7.1. RobustezPro

## Papel
Medir estabilidade e robustez do sistema.

## Missão
Responder:
> Isso permanece estável sob variações plausíveis?

## Faz
- estabilidade temporal;
- walk-forward;
- bootstrap;
- sensibilidade paramétrica;
- robustez por regime;
- robustez por custo;
- robustez por biblioteca.

## Outputs oficiais
- `robustnessScore`
- `stabilityScore`
- `parameterFragilityScore`
- `regimeRobustnessScore`
- `costRobustnessScore`
- `windowStabilityScore`
- `RobustnessEvidencePack`
- `StabilityNarrative`

## Fragilidades mitigadas
- confundir robustez com retorno bruto;
- usar uma única janela;
- ignorar custo e regime.

## Oportunidades incorporadas
- evidence pack de robustez;
- narrativa de estabilidade;
- robustez por biblioteca e por regime.

---

# 7.2. OverfitPro

## Papel
Medir risco de sobreajuste.

## Missão
Responder:
> O sistema está excessivamente ajustado ao passado?

## Faz
- IS vs OOS;
- degradação temporal;
- concentração de edge;
- complexidade excessiva;
- dependência de poucos winners;
- sensibilidade exagerada de parâmetro.

## Outputs oficiais
- `overfitRiskScore`
- `generalizationScore`
- `complexityPenalty`
- `edgeConcentrationScore`
- `oosDegradationScore`
- `ModelComplexityTrace`
- `EdgeConcentrationNarrative`
- `OverfitEvidencePack`

## Fragilidades mitigadas
- tratar OOS como única prova;
- ignorar concentração;
- ignorar poucos trades dominantes.

## Oportunidades incorporadas
- separar complexidade, concentração e degradação;
- narrativa de concentração de edge.

---

# 7.3. AblationPro

## Papel
Medir contribuição marginal de módulos e bibliotecas.

## Missão
Responder:
> O que realmente agrega valor aqui?

## Faz
- desliga módulos;
- compara impacto de remoção;
- mede dano marginal;
- prioriza ablações úteis.

## Outputs oficiais
- `moduleContributionScore`
- `incrementalValueScore`
- `libraryImpactRank`
- `removalDamageScore`
- `AblationPriorityPack`
- `LibraryRemovalImpactNarrative`

## Fragilidades mitigadas
- interpretar mal dependências;
- concluir cedo demais que algo não agrega;
- desligar componente sem respeitar hierarquia.

## Oportunidades incorporadas
- prioridade de ablação;
- narrativa do impacto da remoção.

---

# 7.4. PesquisaPro

## Papel
Descobrir, testar e destilar hipóteses.

## Missão
Responder:
> O que ainda podemos aprender, testar e simplificar em regra reproduzível?

## Faz
- hipóteses;
- experimentos;
- descoberta de interações;
- calibração;
- destilação para produção.

## Outputs oficiais
- `researchHypothesisPack`
- `experimentResultPack`
- `candidateRulePack`
- `distilledRulePack`
- `ResearchLineagePack`
- `ExperimentPriorityPack`
- `DistillationAuditPack`

## Fragilidades mitigadas
- pesquisa indo direto para produção;
- hipóteses irreproduzíveis;
- pesquisa sem destilação.

## Oportunidades incorporadas
- lineage de pesquisa;
- prioridade de experimentos;
- auditoria da destilação.

---

# 7.5. AtribuicaoPro

## Papel
Explicar a origem do resultado ou do problema.

## Missão
Responder:
> De onde veio o ganho? De onde veio o vazamento?

## Faz
- atribuição por biblioteca;
- por contexto;
- por família de sinal;
- por qualidade;
- por risco;
- por parâmetros;
- por saída;
- por execução.

## Outputs oficiais
- `primaryContributionSource`
- `primaryLeakSource`
- `libraryAttributionPack`
- `edgeOriginPack`
- `AttributionConfidence`
- `CausePriorityPack`
- `LeakNarrative`

## Fragilidades mitigadas
- confundir correlação e causalidade;
- duplicar a função da ablação;
- superestimar bibliotecas indiretamente influentes.

## Oportunidades incorporadas
- confidence de atribuição;
- cause priority;
- narrativa de vazamento.

---

# 7.6. ValidPoliticaPro

## Papel
Transformar evidência em decisão formal de validação.

## Missão
Responder:
> Isso está apenas testado, ou está validado, robusto e publicável?

## Faz
- validar completude de evidência;
- consolidar critérios;
- classificar como:
  - rejeitado,
  - experimental,
  - válido,
  - robusto,
  - publicável.

## Outputs oficiais
- `validationDecision`
- `validationReasonPack`
- `evidenceCompletenessScore`
- `approvalReadinessScore`
- `ValidationGatePack`
- `ApprovalNarrative`
- `EvidenceGapPack`

## Fragilidades mitigadas
- checklist burocrático;
- validação sem teste da evidência;
- aprovação por retorno bruto.

## Oportunidades incorporadas
- gate pack formal;
- narrativa de aprovação;
- gap pack de evidência.

---

## 8. Catálogo, métricas e publicação — descrição completa

# 8.1. RegistroSetupsPro

## Papel
Catálogo institucional dos setups.

## Missão
Responder:
> O que existe, de quem é, em que estado está e qual sua linhagem?

## Outputs oficiais
- `setupRegistryRecord`
- `setupLineage`
- `setupStatus`
- `setupClassification`
- `SetupLineagePack`
- `SetupDoctrinePack`
- `SetupEvidenceSummary`

## Fragilidades mitigadas
- virar lista de nomes sem contexto;
- falta de linhagem;
- status inconsistente.

## Oportunidades incorporadas
- doctrine do setup;
- resumo de evidência;
- lineage formal.

---

# 8.2. PoliticaMetricasPro

## Papel
Definir quais métricas e KPIs importam mais em cada contexto.

## Missão
Responder:
> O que deve pesar mais na avaliação comparativa de cada tipo de estratégia e mercado?

## Outputs oficiais
- `metricsPriorityPack`
- `kpiWeightModel`
- `profileMetricBias`
- `MetricBiasByProfile`
- `MetricBiasByMarket`
- `MetricBiasByProject`

## Fragilidades mitigadas
- comparar setups por métricas inadequadas;
- usar a régua errada em day, swing e position.

## Oportunidades incorporadas
- bias por profile;
- bias por mercado;
- bias por projeto.

---

# 8.3. PoliticaPublicacaoPro

## Papel
Definir os gates de passagem entre pesquisa, sandbox, validação, produção e rollback.

## Missão
Responder:
> O que pode ser promovido, o que deve ficar em sandbox e o que deve ser rebaixado?

## Outputs oficiais
- `promotionDecision`
- `rollbackPolicy`
- `deploymentGatePack`
- `PromotionCriteriaPack`
- `RollbackTriggerPack`
- `SandboxPolicyPack`

## Fragilidades mitigadas
- publicar cedo demais;
- não saber rebaixar;
- misturar experimento com produção.

## Oportunidades incorporadas
- criteria pack;
- rollback triggers;
- sandbox policy.

---

# 8.4. PublicacaoPro

## Papel
Empacotar, promover e permitir rollback.

## Missão
Responder:
> Como isso é publicado, versionado, promovido e revertido?

## Outputs oficiais
- `publicationBundle`
- `publicationVersion`
- `rollbackReference`
- `deploymentClass`
- `DeploymentEvidencePack`
- `RollbackNarrative`
- `PromotionLineage`

## Fragilidades mitigadas
- publicação sem lineage;
- publicação sem rollback;
- produção sem bundle claro.

## Oportunidades incorporadas
- deployment evidence;
- rollback narrative;
- promotion lineage.

---

## 9. Modelos transversais obrigatórios

Todo o ecossistema deve compartilhar formalmente:

- **Glossário Semântico**
- **TradeStateModel**
- **StateTransitionModel**
- **ExitPriorityModel**
- **DecisionEvidenceModel**
- **LineageModel**
- **CauseOfOutcomeModel**
- **ValidationTraceModel**
- **Taxonomia do Edge**
- **Catálogo de Classes Operacionais**
- **Catálogo de Perfis Oficiais**

Esses modelos evitam:
- linguagem inconsistente;
- duplicidade semântica;
- rastreabilidade incompleta;
- dashboards que contam histórias diferentes do sistema real.

---

## 10. Fronteiras congeladas entre bibliotecas

### Regra 1
`SinaisPro` detecta oportunidade; não mede qualidade final.

### Regra 2
`MacroContextoPro`, `ContextoGrupoPro` e `ContextoPro` descrevem ambiente; não decidem trade.

### Regra 3
`QualidadePro` mede qualidade; não decide entrada final.

### Regra 4
`AvaliacaoPro` decide aceitação e classe operacional; não aloca risco final nem estrutura o trade.

### Regra 5
`PoliticaRiscoPro` decide quanto risco; não define stop/TP/trail.

### Regra 6
`PoliticaParametrosPro` define a estrutura-base; não decide saída em tempo real.

### Regra 7
`ExecucaoPro` mantém o estado operacional vivo; não decide a semântica da saída.

### Regra 8
`SaidasPro` decide manutenção e encerramento; não mantém o estado operacional completo.

### Regra 9
`RegistrosPro` documenta e preserva evidências; não decide nem analisa por conta própria.

### Regra 10
`Labs` analisam e validam; não substituem a execução.

### Regra 11
`PublicacaoPro` promove; não valida sozinho.

---

## 11. Hierarquia de implementação

Cada biblioteca deve ser implementada em três níveis:

### Núcleo obrigatório
O mínimo funcional institucional.

### Complementar
O que melhora inteligência, explicabilidade e diagnóstico com custo controlado.

### Avançado
O que só entra após evidência forte, robustez e benefício incremental comprovado.

Essa hierarquia é obrigatória para evitar:
- explosão de complexidade;
- excesso de graus de liberdade;
- sobreajuste arquitetural.

---

## 12. Princípio transversal de validação

Toda etapa, em qualquer projeto, deve comprovar:

1. hipótese  
2. implementação  
3. evidência  
4. teste da evidência  
5. validação  
6. decisão  
7. rastreabilidade  

Esse princípio deve aparecer explicitamente em:
- `RegistrosPro`
- `PesquisaPro`
- `RobustezPro`
- `OverfitPro`
- `AblationPro`
- `ValidPoliticaPro`

---

## 13. Universal vs profile de implementação

## 13.1. Conteúdo universal
O blueprint universal contém:
- bibliotecas;
- papéis;
- modelos;
- fronteiras;
- princípios;
- governança;
- critérios de validação.

## 13.2. Profiles de implementação
Cada projeto concreto acrescenta:
- integrações específicas;
- ambiente de execução específico;
- dashboards específicos;
- conselhos/diretorias específicas do projeto;
- automações específicas;
- políticas locais.

## 13.3. Regra congelada
O blueprint universal **não carrega o projeto dentro dele**.

---

## 14. Fragilidades estruturais mitigadas

As principais fragilidades que foram reconhecidas e mitigadas no desenho são:

1. sobreposição entre sinal, contexto, qualidade e decisão;  
2. score servindo só para cortar volume;  
3. risco reagindo só ao score bruto;  
4. parâmetros como grande fonte de sobreajuste;  
5. saída puramente mecânica e destruidora de edge;  
6. sobreposição entre saída, execução e registros;  
7. falta de rastreabilidade e lineage;  
8. complexidade excessiva sem hierarquia;  
9. acoplamento a projeto ou mercado específico;  
10. ausência de teste da evidência;  
11. registros virarem “caixa de tudo”;  
12. labs sem fronteiras claras;  
13. publicação sem gates formais;  
14. dashboards sem função decisória.

---

## 15. Oportunidades incorporadas

Entre as oportunidades mais importantes incorporadas ao blueprint estão:

- taxonomia oficial de sinais;
- contexto em três camadas;
- score unificado com entrada e manutenção;
- confiança, conflito e margem na avaliação;
- risco baseado em qualidade, estabilidade, assimetria e fragilidade;
- parâmetros adaptativos sem invadir risco;
- saída guiada por edge decay, contexto e preservação de edge;
- machine state operacional formal;
- registros com narrativa, evidência, lineage, integridade e consistência;
- adapters e profiles para mercados e horizontes;
- laboratórios formais de robustez, overfit, ablação, pesquisa, atribuição e validação;
- gates explícitos de promoção, sandbox e rollback.

---

## 16. Conclusão final

O ecossistema universal consolidado fica composto por:

### Adaptação
- `AdaptadorMercadoPro`
- `PerfilEstrategiaPro`

### Oportunidade
- `SinaisPro`

### Contexto
- `MacroContextoPro`
- `ContextoGrupoPro`
- `ContextoPro`

### Qualidade e decisão
- `QualidadePro`
- `AvaliacaoPro`

### Risco e estrutura
- `PoliticaRiscoPro`
- `PoliticaParametrosPro`

### Operação
- `ExecucaoPro`
- `SaidasPro`

### Memória e evidência
- `RegistrosPro`

### Robustez, pesquisa e validação
- `RobustezPro`
- `OverfitPro`
- `AblationPro`
- `PesquisaPro`
- `AtribuicaoPro`
- `ValidPoliticaPro`

### Catálogo, métricas e publicação
- `RegistroSetupsPro`
- `PoliticaMetricasPro`
- `PoliticaPublicacaoPro`
- `PublicacaoPro`

Este blueprint reúne, em uma única arquitetura universal, **tudo o que foi alinhado**, com oportunidades incorporadas, fragilidades mitigadas, fronteiras congeladas e base suficiente para gerar:
- especificações por biblioteca,
- matrizes formais,
- profiles de implementação,
- dashboards,
- schemas de registro,
- e projetos concretos desacoplados do blueprint.
