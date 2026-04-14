# ADR 002 — Pydantic Contracts e Type Enforcement (Wave 1.5)

## Status
- **Status**: **ACEITA**
- **Data**: 2026-04-01
- **Solicitante**: Diretoria de Arquitetura e Governança

---

## 1. Contexto e Problema
O IGTR estava operando com dicionários Python simples para trafegar dados entre as bibliotecas (`SinaisPro`, `QualidadePro`, etc.). 
Havia risco de regressão silenciosa caso uma camada alterasse um campo esperado pela camada seguinte sem aviso prévio. O Blueprint v5 exige "Contratos Claros" (Seção 1.9 e 3.4).

---

## 2. Decisão
Implementar a biblioteca **Pydantic** para definir contratos de dados obrigatórios (`src/core/contracts.py`).
- Todas as bibliotecas universais DEVEM validar o output via `model_dump()` e `**kwargs` antes de retornar.

---

## 3. Alternativas Consideradas
- **Dataclasses**: Nativas, mas sem validação de tipo robusta e coerção automática.
- **Dicionários (Estado Atual)**: Alta flexibilidade, baixíssima segurança.

---

## 4. Impacto
- **Positivo**: Erros de contrato interrompem o pipeline imediatamente, impedindo a propagação de dados corrompidos.
- **Negativo**: Ligeiro overhead de performance (insignificante para o volume atual de dados de swing trade).

---

## 5. Relação com o Blueprint
- **Aderência**: 100% (Princípio de Desacoplamento e Mitigação de Erro - Seção 1.11).

---

## 6. Rollback
- Reversão para dicionários simples via cast `dict()`, porém com perda total de governança de dados.
