# Process View & Arquitetura de Execução (Wave 3.5 Institucional)

Este documento atesta o processo sequencial determinístico e as responsabilidades institucionais para o ciclo operacional ponta a ponta do IGTR.

## 1. Fluxo Determinístico B3
```mermaid
graph TD
    A[Market Data Ingest] --> B[Feature Pipeline]
    B --> C[Master Setup Detection]
    C --> D[Macro/Context Ranking]
    D --> E[Sovereign DB Persistence]
    E --> F[Shadow Engine Validation]
    F --> G[Enforcement & Limit Check]
    G --> H[Final Arbitrage / Go-No-Go]
    H --> I[Audit Trail Logging]
```

## 2. Mapa de Dependências
- **A. Data Providers Internos**: Depende intrinsecamente do estado do `market_data_institutional_v1.db` mantido pela **Diretoria de Dados**.
- **B. Modelos e Setups**: Restringe-se aos modeladores estritamente versionados e auditados em Base Code (ex. PULLBACK_V8, IBREAK_V12) validados por **Engenharia Quantitativa**.
- **C. Monitoramento Reativo (Telegram/Hooks)**: Funciona assincronamente com failover. Em caso de timeout da API do Telegram (limite de tráfego), o evento deve ficar restrito e re-agendado no daemon persistente para manter Integridade de Processo.

## 3. Resiliência: Pontos de Falha e Controle Operacional
| Fallback Point | Responsável Institucional (Blueprint 2.4) | Cenário de Falha Primário | Resiliência Ativa Configurada |
| :--- | :--- | :--- | :--- |
| Database Lock Timeout | Diretor de Infraestrutura (SRE) | Contagem excessiva de sinais em disco. | Retry backoff exponencial implementado nas leituras com pragmas WAL ativados. |
| Violação Limite R$ | Diretor de Gov Operacional | Erro humano na injeção ou excesso de volatilidade simultânea. | Enforcement Kill Switch automático no Orquestrador se Loss Diário exceder (Trailing Limit). |
| Persistência Vazia | Diretor de QA e Auditoria | Bugs de persistência (Falha passada resolvida). | Script guardião (B4) bloqueando deploy ao detectar anomalias ou vazios pós-simulação (Audit Existence Tracker). |
