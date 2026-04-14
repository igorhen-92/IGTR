# IGTR Dashboard Access (Block 25)
- **URL**: [Direct Access](A execução atual identificou corretamente NO-GO por market data stale.

Agora tornar o sistema AUTÔNOMO para resolver isso.

Adicionar ao plano e execução:

BLOCO 23 — AUTO-UPDATE MARKET DATA (CRÍTICO)

Quando detectar:

* market_data_freshness != D-1 útil

Executar automaticamente:

1. Acionar pipeline de ingestão de market data

2. Atualizar dados até D-1 útil

3. Validar:

   * completude
   * integridade
   * cobertura do universo

4. Reprocessar completamente:

   * features
   * radar
   * setups
   * ranking
   * sinais

5. Atualizar:

   * igtr_sovereign.db
   * dashboard

6. Revalidar:

   * dashboard_sync_status
   * match_rate

7. Regerar:

   * swing_report

8. Só então:

   * liberar envio para Make + Telegram

REGRAS:

* não permitir execução manual
* não permitir bypass
* stale data deve sempre acionar auto-update
* se update falhar → manter NO-GO e registrar incident

BLOCO 24 — REPROCESSAMENTO DE BACKTEST DINÂMICO

Após atualização de market data:

* reexecutar backtest dos setups ativos

* atualizar métricas:

  * score
  * ranking
  * elegibilidade

* garantir consistência entre:

  * backtest
  * shadow
  * decisão atual

BLOCO 25 — LINK DO DASHBOARD (OBRIGATÓRIO)

Entregar:

* URL de acesso ao dashboard
* ambiente (local / cloud)
* instruções de acesso
* dataset carregado
* timestamp do último update

Regra:

* sem link funcional = não aprovado

BLOCO 26 — CICLO DIÁRIO AUTÔNOMO

Implementar rotina diária:

1. validar market data D-1
2. auto-update se necessário
3. reprocessar pipeline
4. validar dashboard
5. gerar relatório
6. enviar Make + Telegram
7. registrar DAILY_MASTER_LOG

Classificar cada dia:

* OPERACIONAL_OK
* OPERACIONAL_COM_RESTRICAO
* OPERACIONAL_BLOQUEADO

REGRAS FINAIS:

* sistema deve ser auto-curativo para dados
* não depender de intervenção manual
* não emitir indicação com dado stale
* não considerar execução concluída sem envio confirmado
)
- **Ambiente**: Produção Institucional (Elite v4.0)
- **DataSet**: `setups_prod.json` (RECONCILIADO)
- **Instruções**:
  1. No terminal, execute `python src/dashboard/app.py`.
  2. Acesse via navegador o link acima.
  3. Verifique o Health Check em `/api/health` para confirmar Sincronia D-1.
