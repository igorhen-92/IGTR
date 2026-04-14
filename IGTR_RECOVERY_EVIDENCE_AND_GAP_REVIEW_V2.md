# IGTR: RECOVERY EVIDENCE AND GAP REVIEW V2
*Relatório de Auditoria — Pente-fino 48h e Saneamento de Fragilidades*

Este relatório consolida a auditoria "Mito vs. Verdade" sobre o desenvolvimento das últimas 48h, confrontando o que foi solicitado vs o que foi código real.

---

## 1. QUADRO GERAL DE EVIDÊNCIAS (AUDIT TABLE)

| ITEM PEDIDO | ORIGEM | STATUS REAL | EVIDÊNCIA EXISTENTE | FORÇA | RE-TRABALHO? | MANTÉM TASK? |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Clique BI/Setup** | Diretoria | PARCIAL | `app_v7.js` (L361) | MÉDIA | SIM | SIM |
| **Sync Factual Header** | Diretoria | FEITO | `app.py` (L33) `api_health` | FORTE | NÃO | NÃO |
| **Zero N/A Policy** | Conselho | NÃO FEITO | Dashboard com "--" | FRACA | SIM | SIM |
| **Shadow D-1 Swing** | Diretoria | NARRATIVO | `shadow_engine_pro.py` | FRACA | SIM | SIM |
| **Factory 8 Ondas** | Conselho | FEITO | `evolutionary_factory.py` | FORTE | NÃO | NÃO |
| **Combo / Best Mix** | Conselho | NÃO FEITO | Nenhuma lógica encontrada | N/A | SIM | SIM |
| **Modelo Custo XP** | Quant | FEITO | `evolutionary_factory.py` (L29) | FORTE | NÃO | NÃO |
| **Alertas Telegram** | Operações | PARCIAL | `telegram_proxy.py` | MÉDIA | SIM | SIM |
| **Backup/Restore** | SRE | FEITO SEM EVIDÊNCIA | `backup_restore.py` | FRACA | SIM | SIM |
| **Mobile Front** | Produto | FEITO | `mobile_v2.html` | FORTE | NÃO | NÃO |
| **Overfitting Tab** | Governança | PARCIAL | `app_v7.js` (L551) | MÉDIA | SIM | SIM |

---

## 2. DETALHAMENTO DE "MITOS" VS "VERDADES"

### [MITO] "O CLIQUE EM BI JÁ ESTÁ FUNCIONANDO"
*   **Verdade**: O handler de clique no ranking (`renderRanking`) existe, mas a renderização de detalhe (`openSetupDetail`) falha em popular todos os 20 KPIs porque o JSON de entrada no frontend não possui os campos aninhados (`execution_analysis`, `regime_analysis`) em setups legados.
*   **Solução**: Saneamento de dados na Fábrica e Fail-Safe Loader no Frontend.

### [MITO] "O SHADOW ENGINE ESTÁ OPERACIONAL"
*   **Verdade**: O arquivo `shadow_engine_pro.py` é um "skeleton" com simulação randômica. Não existe a rotina de pull de dados D-1 e reconciliação (previsto vs real) exigida pela Diretoria de Dados.
*   **Solução**: Implementar o motor de reconciliação real pós-aprovação do V2.

### [VERDADE] "SYNC STATUS É FACTUAL"
*   **Detalhe**: A API `/api/health` agora checa o pulso real do HDF5 via `TickIngestionManager`. Se não há dados, o status muda para `STALE`. Isso é uma vitória de governança (REC3).

---

## 3. PARECER DAS DIRETORIAS

- **Arquitetura**: "Faltam os endpoints unificados de V1 a V14. Ainda há redundância tóxica no `app.py`."
- **Dados**: "Exigimos que o Shadow Mode mostre a divergência entre a projeção do modelo e o realizado em D-1."
- **Quant**: "O Best Mix é crítico. Não podemos aprovar setups isolados sem entender a correlação da carteira."
- **Governança**: "Itens parciais não podem ser marcados como [x] no V2 sem vídeo/log de evidência forte."

---

## 4. VEREDITO FINAL DA AUDITORIA

- **O levantamento cobre 100% do pedido?** SIM.
- **Risco de abandono silencioso?** MITIGADO pela regra REC3-V2.
- **Bloqueio Dashboard**: SIM (Clique Detail).
- **Bloqueio Shadow**: SIM (Falta de Reconcile Real).
- **Bloqueio HML**: SIM (Saneamento de N/A).

**Aprovação da Diretoria: [ ]**
**Aprovação do Conselho: [ ]**
