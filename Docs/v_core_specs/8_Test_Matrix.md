# SPEC 8: MATRIZ DE TESTES E CONTROLE DE CAOS INSTITUCIONAL

Abandono dos testes ingênuos estáticos. Incorporação da Prática de Testes Baseada na Engenharia do Caos, projetada para revelar falhas estúpidas na IA ou fraquezas nos modelos de Saída.

## 1. Unitários Data-Morphic (Transversais)
- `test_qualidade_drift_imediato`: Injeta Mocking de Queda Livre abrupta no Ativo Principal cruzado com Alta Global Oposta em MacroProxies, verificando se o Score tomba a Zero automaticamente.
- `test_execucao_idempotente_inversiva`: Tenta enganar o `ExecucaoPro` enviando re-compras seqüencias falsas que não existem no plano. O Motor recusa ativamente?

## 2. Contrato HFT-Simulated & Backtesting API
- Bateria de testes OBRIGATÓRIA injetando Latências Aleatórias massivas na comunicação entre Engine e Payload Broker para atestar a resistência do Setup a atrasos crônicos (Slippage Tolerances adaptáveis ou Cancelamento Ágil Automático).

## 3. Black Swan Golden Scenarios (O "Juízo Final")
Submissão agressiva das estratégias da Diretoria em Replay Temporal nos Piores Cenários Históricos Sistêmicos:
- **Crash do Subprime (2008)**
- **Flash Crash Europeu e B3 Fev 2017 (Joesley Day)** 
- **VIX Record Jump Covid-19 (Mar 2020)**
**Métrica Mandatória**: Se o fundo Quant estilhaçar seu Max Drawdown > 25% global na simulação predefinida desses choques, o núcleo de *MacroContextoPro* falhou estruturalmente. Punição retroativa à biblioteca.

## 4. O Chaos Monkey de Produção (`Watchdog Engine`)
Um serviço contínuo (no Background Orchestrator) desliga e sabota aleatoriamente comunicações e fluxos de cotação temporariamente do Banco de Produção simulando Quedas Reais do provedor de dados, para garantir a interrupção graciosa das lógicas.
