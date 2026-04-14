# IGTR_Runtime_Truth_Reconciliation_V1

Este documento atua como reconciliação formal entre os claims passados e a averiguação profunda de runtime.

## Tabela de Reconciliação Material

| Item | Claim Declarado (Task/Plano) | Evidência Real Contrária | Status Verdadeiro | Ação Corretiva |
|---|---|---|---|---|
| **Bloco 1: KPIs e Fallbacks** | Dashboard 100% carregado sem "--". | Abas de Liquidez, DNA e Execução do Setup Detail contém dezenas de "--". | **[!] FALSO COMPLETO** | Back-preencher payload ausente no Engine. |
| **Bloco 5: Gráficos Preenchidos**| Todos os gráficos funcionam. | Gráficos Radiares e Heatmaps de Liquidez/Execução estão em branco no modal. | **[!] INCOMPLETO** | Orquestrador deve enviar os arrays estatísticos (`distribution_data` etc). |
| **Bloco 2: Sync Status** | Sync Soberano Ativo. | Header retorna `SYNC_UNKNOWN (N/A)`. | **[!] DEGRADADO** | Sanear a API de Heath (`app.py` integrando com o `TickIngestionManager`). |
| **Bloco 4: Validador** | Setup inválido é bloqueado. | Setups com Dicionários aninhados vazios ainda passaram pro frontend. | **[!] INEXISTENTE/FRÁGIL** | Endurecer o schema contract para varrer dicionários e recusar instâncias parciais. |

## Diagnóstico da Causa Raiz Técnica

**Causa Classificada:** *Payload Incompleto / Validator Insuficiente*

**Explicação Técnica:**
O `app_v7.js` consome até 120 variáveis estatísticas distribuídas em chaves aninhadas (`execution_analysis`, `regime_analysis`, `liquidity_analysis`). O print e a aprovação anterior focaram na *Grid Principal* e no *Banner de Sizing* recém-implantado. No entanto, o `engine.py` / `evolutionary_factory.py` falhou em preencher a completude de *todos* os dicionários internos para os 200 setups. 

Quando o JS tenta ler `s.liquidity_analysis.accumulated_slippage_pct`, ele recebe `undefined`, que o formatador `f2()` converte em `--`. Gráficos que dependem de arrays multidimensionais nesses mesmos nós quebram e não renderizam. O erro é 100% sistêmico de backend/persistência, que entregou um payload de "Soberania Virtual" incompleta na profundidade.

**Resumo de Ação Imediata:** O JSON Contract no backend não pode validar apenas as *Root Keys*. Deve exigir a árvore OOS/Regimes inteira, gerando *zeroes/defaults* via numpy se a estatística não for possível, para garantir integridade estrutural perante o UI.
