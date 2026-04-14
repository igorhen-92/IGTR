# IGTR_RECOVERY_ARCHITECTURE_DELTA_V2
*Especificação Técnica: Motor de Integração Shadow e Combinador de Setups*

Este documento detalha o delta arquitetural necessário para suportar as novas exigências da Diretoria de Dados e Conselho no REC3-V14.

---

## 🏗️ 1. INTEGRAÇÃO SHADOW ENGINE -> DASHBOARD

### Fluxo de Dados (Shadow Lineage)
1.  **Ingestão D-1**: O `ShadowEnginePro` dispara uma requisição de cotação via `TickIngestionManager` para o fechamento do dia anterior (D-1).
2.  **Reconciliação**: O motor processa o `net_profit` projetado vs o observado no candle real.
3.  **Registro de Divergência**: A métrica de "Performance Drift" é registrada num cache de persistência diária (HDF5 or JSON).
4.  **Exposição API**: Endpoint `/api/v14/shadow/reconcile` expõe o delta no Cockpit.

---

## 🧱 2. MOTOR DE COMBINAÇÃO ÓTIMA (BEST MIX)

### Arquitetura do Combinador (Matrix Logic)
- **Input**: Lista de todos os setups na base `setups_prod.json`.
- **Filtro de Correlação**: Matriz Asset vs Asset com threshold de 0.70 (Sovereign Gate).
- **Heurística de Mix**:
    - **Asset Diversity**: Máximo de 3 setups por ativo.
    - **TF Diversity**: Mix obrigatório (M5, M15 e H1).
    - **Score Institutional**: Média ponderada de PnL e Robustness.
- **Output**: Um objeto `BestMixBundle` contendo o ID dos setups selecionados para a carteira do conselho.

---

## ⚡ 3. UNIFICAÇÃO DE APIS (PROTOCOL V14)

### Endpoints Substituídos
| ANTIGO | NOVO (REC3-V14) | MUDANÇA |
| :--- | :--- | :--- |
| `/api/v4/setups` | `/api/v14/setups` | Schema Pydantic 100% Obrigatório |
| `/api/v7/setups` | `/api/v14/setups` | Alias temporário para transição |
| `/api/v4/setup/{id}`| `/api/v14/setup/{id}`| Retorno de modelo aninhado integral |

### Fail-Safe Protocol
- Se o carregamento de `setups_prod.json` falhar em validar contra o `SovereignSetupModel`, o sistema ativa o canal de **Resilience Mode** (Lendo do `.bak`).

---

## 📱 4. MOBILE CONTROL LAYER

### Sincronismo (Control Plane)
- A visão mobile enviará comandos `PAUSE` / `RESUME` via `/api/v9/inbound`.
- O payload de retorno conterá o status do Watchdog e do Shadow Engine.
