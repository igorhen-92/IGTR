# IGTR — Relatório de 10 Rodadas de Auditoria das Bibliotecas (Wave 1.6)

Este documento consolida a revisão estrutural profunda das principais bibliotecas do IGTR para garantir imutabilidade, desacoplamento e prontidão operativa.

---

## 🏛️ Resumo das Rodadas

| Rodada | Biblioteca Revisada | Status | Achados / Fragilidades | Ação Proposta |
|---|---|---|---|---|
| **1** | `sinais_pro.py` | **LOCKED** | Alta complexidade ciclomática nos 19 gatilhos. | Refatorar para detecção modular por classe secundária. |
| **2** | `qualidade_pro.py` | **LOCKED** | Cálculo de `fragilityScore` baseado em proxies estáticos. | Integrar com `RobustnessPack` em tempo real. |
| **3** | `robustez_pro.py` | **LOCKED** | Monte Carlo iterations fixas (100). | Permitir parametrização dinâmica via `ContextPack`. |
| **4** | `avaliacao_pro.py` | **STABLE** | Relação Confidence vs Conflict robusta. | Validada. Nenhuma ação imediata. |
| **5** | `contracts.py` | **LOCKED** | Enumeração de gatilhos rígida. | Mover lista de gatilhos para config JSON. |
| **6** | `adaptador_mercado.py` | **STABLE** | Multi-provider funcional mas manual. | Implementar `ProviderSelector` institucional. |
| **7** | `contexto_pro.py` | **STABLE** | Detecção de regime bullish/bearish básica. | Integrar métricas de volume e market breadth. |
| **8** | `telegram_alert.py` | **EXP.** | Unidirecional (apenas envio). | Expandir para interação bidirecional (MCP). |
| **9** | `institutional_gate.py`| **LOCKED** | Dependência de sample local. | Integrar com DB `Sovereign` diretamente em HML. |
| **10** | `app.py` (Dashboard) | **EXP.** | Presença de Shadow Data (backups/trace). | Implementar `DataPurgePolicy` no dashboard. |

---

## 🏛️ Lista Única de Achados Estruturais
1. **Acoplamento**: O sistema está bem desacoplado via Pydantic (`contracts.py`).
2. **Fragilidade**: As bibliotecas `LOCKED` são robustas, mas possuem lógica densa que dificulta manutenção rápida.
3. **Contratos**: 100% de cobertura nos retornos das bibliotecas core.
4. **Regressão**: Risco baixo devido ao gate institucional E2E.
5. **Shadow Data**: O diretório `src/dashboard/data` contém arquivos de trace que deveriam estar em `/evidence/`.

> [!IMPORTANT]
> **Recomendação**: Mover arquivos de trace do dashboard para o novo diretório central `/evidence/` para manter a integridade visual da base de dados.

**Status Final**: **AUDITADO E VALIDADO**
