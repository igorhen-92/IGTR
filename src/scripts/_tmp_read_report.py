import json
with open('evidence/daily_reports/2026-04-01.json','r',encoding='utf-8') as f:
    r = json.load(f)
print('=== CONTEXTO ===')
print(json.dumps(r['market_context'], indent=2, ensure_ascii=False))
print()
print('=== METRICAS CARTEIRA ===')
for k,v in r['portfolio_metrics'].items():
    print(f'  {k}: {v}')
print()
print('=== CARTEIRA (8 trades) ===')
for t in r['trades']:
    print(f"  {t['asset']:8s} {t['direction']:5s}  E:{t['entry']:8.2f}  S:{t['stop']:8.2f}  T:{t['target']:8.2f}  Qty:{t['qty']:4d}  Pos:R${t['position_brl']:8.2f}  Risk:R${t['risk_brl']:6.2f}  R:R={t['rr_ratio']:.1f}  WR={t['winrate']:.1f}%  PF={t['profit_factor']:.2f}  Score={t['composite_score']:.3f}")
print()
print('=== NOTAS OPERACIONAIS ===')
for k,v in r['operational_notes'].items():
    print(f'  [{k}] {v}')
print()
print('=== SETORES ===')
for s,d in r['market_context']['sectors'].items():
    print(f"  {s}: {d['strength']} (avg={d['avg_change']}%)")
