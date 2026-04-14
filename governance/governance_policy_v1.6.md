# IGTR — Política de Governança e Versionamento (Wave 1.6)

Este documento estabelece as regras obrigatórias para alteração de componentes e versionamento do IGTR.

---

## 🏛️ Classificação de Imutabilidade

| Classe | Definição | Componentes Atuais | Regra de Mudança |
|---|---|---|---|
| **LOCKED** | Componente core, validado e imutável. | `sinais_pro`, `qualidade_pro`, `robustez_pro`, `contracts`. | Proibida sem **Change Request (CR)** e aprovação da Diretoria. |
| **STABLE** | Componente funcional em produção assistida. | `avaliacao_pro`, `contexto_pro`, `market_adapter`. | Permitida com **Evidência de Sucesso** e E2E Gate Institucional. |
| **EXP.** | Componente em sandbox ou desenvolvimento. | `dashboard_pro`, `telegram_pro`, `mcp_gateway`. | Desenvolvimento ágil sem burocracia, até atingir maturidade STABLE. |

---

## 🏛️ Política de Versionamento GitHub

1. **Tagging Semântico**: O sistema segue o padrão `vMAJOR.MINOR.PATCH`.
    - `v1.5.x`: Hardening de Contratos (LOCKED).
    - `v1.6.x`: Consolidação Mestra e Saneamento Institucional (Atual).
2. **Releases Institucionais**: Toda promoção de componente `LOCKED` ou `STABLE` para homologação deve possuir uma Release Tag no GitHub.
3. **Snapshots**: Antes de qualquer evolução de Wave, um snapshot da base de dados e dos parâmetros vigentes deve ser persistido.
4. **Merge Rule**: Nenhuma mudança em `LOCKED` entra na branch principal sem o log do `institutional_e2e_gate.py` no PR.

---

## 🏛️ Regra de Ouro (Aderência)
- **Nada muda sem Task Mestre.**
- **Nada muda sem Plan Mestre.**
- **Nada muda sem Prova Física.**
- **Nada muda sem conformidade com o Blueprint v5.**

**Data da Política**: 2026-04-02
**Aprovação**: Diretoria de Segurança e Governança
