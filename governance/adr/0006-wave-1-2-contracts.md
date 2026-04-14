# ADR 0006: Wave 1.2 - Dashboard Governance and Sovereign Contracts

## Contexto
O Dashboard V14 estava apresentando falhas devido a mudanças silenciosas na estrutura de dados dos setups.

## Decisão
Implementamos a **Arquitetura de Contratos Soberanos**.
- **contracts.py**: Centralizamos todos os modelos Pydantic (`ContextPack`, `SignalPack`, `QualityPack`, `RobustnessPack`, `DecisionPack`).
- **Gate de Validação**: Toda ingestão (`setups_prod.json`) passa por uma camada de validação Pydantic para impedir falhas de renderização (evitando estados `N/A` ou `undefined`).
- **Dashboard Separation**: O layout do Dashboard foi segregado das decisões lógicas.

## Status
**RETROATIVO / ACEITO**

## Consequências
- **Positivas**: Estabilidade 100% no carregamento de setups; rastreabilidade de erro em campo específico.
- **Negativas**: Pequeno overhead de performance na inicialização para validar 70+ setups extensos.
