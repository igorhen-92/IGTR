# ADR 0009: Wave 1.5 - Hardening and E2E Institutional Gate

## Contexto
O risco de regressão funcional após updates no Dashboard ou em novas waves era alto sem provas físicas de sucesso sistemático.

## Decisão
Implementamos o **Hardening Protocol**.
- **src/scripts/institutional_e2e_gate.py**: Teste de integração obrigatório que valida o pipeline completo (Data -> Signal -> Quality -> Decision).
- **LOCKED status**: Bibliotecas core (`sinais_pro`, `qualidade_pro`, `robustez_pro`) foram congeladas para impedir alterações sem Change Request.
- **Evidence Persistence**: Prova física obrigatória em `/evidence/` para toda promoção a produção.

## Status
**RETROATIVO / ACEITO**

## Consequências
- **Positivas**: Rigor institucional; fim das "correções silenciosas" no código em produção.
- **Negativas**: Ciclo de desenvolvimento mais lento devido à necessidade de CRs e Auditoria.
