# ADR 001: Fonte da Verdade (Janela Móvel de 2 Anos)

## Status
Aprovado (Wave 3.5 Institucional)

## Contexto
O IGTR necessitava definir o que constitui a "fonte da verdade" real para seus sinais e operações. A coleta ad-hoc não permite auditoria. Ocorreu uma "persistence failure" onde metadados de execução da fase inicial foram perdidos e não persistidos em bancos auditáveis e rastreáveis. 

## Decisão
A Diretoria formaliza que a fonte da verdade de sinais do IGTR deve consistir SEMPRE em uma janela de **2 anos retroativos a partir do último dia útil (D-1)** para todos os setups operacionais aprovados, rodando em cima dos dados reais da B3 presentes na base de dados `market_data_institutional_v1.db`.
O sistema e script guardião que processa estes dados deve rodar determinística e idempotentemente, para que qualquer conselheiro consiga gerar a trilha do zero sem usar *mocks*.

## Impacto
- **Positivo**: Prova matemática e reproduzível de todas as métricas afirmadas. Qualquer falha na persistência pode ser recriada a frio baseada nos dados B3 históricos.
- **Negativo**: Maior custo de backtest/shadow runtime em `igtr_sovereign.db` por expandir a base mínima exigida para a certificação de um Setup.
- **Owner**: Diretoria de Dados de Mercado e SRE.
