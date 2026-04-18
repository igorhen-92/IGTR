
# PRICING + DELIVERY EVIDENCE REPORT (BRUTE REALITY)
Data: 2026-04-18T03:36:24.478044
Protocolo: V4-INSTITUCIONAL

## 1. PRICING AUDIT (0 DIVERGÊNCIA)
Prova de que o preço de entrada foi sincronizado com o fechamento da market_bars:
Ativo: B3SA3 | Preço Original (Seed): 20.0 | Novo Preço (Market): 19.46 | Ajuste: 0.5399999999999991
Ativo: PETR4 | Preço Original (Seed): 38.5 | Novo Preço (Market): 46.25 | Ajuste: 7.75

## 2. DEDUPLICAÇÃO (DÍVIDA TÉCNICA PAGA)
Ativos selecionados na simulação de duplicidade: ['B3SA3', 'PETR4']
Status: SUCESSO: Ativos unicos

## 3. IDEMPOTÊNCIA (ZERO DUPLICATAS TELEGRAM)
Tentativa 1 (Redundante?): False
Tentativa 2 (Redundante?): True
Status: SUCESSO: Segundo envio bloqueado

## 4. SQL VERIFICATION
```sql
-- Pricing Sync Proof
SELECT asset, entry_price FROM decision_records WHERE decision_id = 'DEC-PROOF-1776494182';
-- Delivery Audit Proof
SELECT * FROM delivery_audit WHERE decision_id = 'DEC-PROOF-1776494182';
```
