# SPEC 7: DE-CONSTRUCTING "ExecManagerPro" (PINE TO IGTR ARCH)

Transmutação do paradigma Legado (Monolítico de Lotes em Série no Pine) para o Paradigma Quântico HFT Modular (Independent State Machines, Python). Superação da barreira de 70.000 linhas da linguagem PineScript.

## 1. O Expurgo Arquitetural Profundo
- **Quebra do Paradigma Candlestick-Centric**: A execução do IGTR deixa de operar em "Bar Closing" estático e migra para a granularidade Data-Agnostic baseada em Vetores. (Prepara a arquitetura para Multi-Ticks ou Multi-Temporais sem mudança de bibliotecas universais).
- **Destruição do Score Único (`ScoringPro` Pine)**: Avaliadores como Filtros não geram aprovação Booleana. Tudo passa a ser modelado por Penalidades Suaves Bayesianas (`QualidadePro`) resultando em Confidence Levels puros.

## 2. Abstração de State Machines Independentes (`ExecucaoPro`)
- PineScript geria Stop e Targets e OCO legados diretamente no broker. O novo `ExecucaoPro` opera OBRIGATORIAMENTE EM MEMÓRIA (Shadow Model em State Machine), independentemente do provedor AWS/Render.
- Total Separação entre "Intenção de Saída" (`SaidasPro`) e "Lógica de Cancelamento e Execução do OMS" (`ExecucaoPro`).

## 3. O Paradoxo do Payload
No sistema passado, se um Make.com desse erro de TimeOut, o TradingView perdia a sincronicidade dos logs.
A nova spec introduz RegistrosPro Assíncrono com Idempotência. Reenvios (Retries) automáticos de sinal no Worker não afetam ordens ativas já disparadas, mantendo o "Ledger" interno de exposição da alocação de `PoliticaRiscoPro` imaculado e resiliente a quedas.
