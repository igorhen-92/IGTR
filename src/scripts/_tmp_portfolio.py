import json
r = json.load(open('evidence/daily_reports/2026-04-01.json','r',encoding='utf-8'))
print('=== CARTEIRA DO DIA ===')
for t in r['trades']:
    print(f"  {t['asset']:8s} {t['direction']:5s} E:{t['entry']:7.2f} S:{t['stop']:7.2f} T:{t['target']:7.2f} Qty:{t['qty']:3d} Pos:R${t['position_brl']:7.0f} Risk:R${t['risk_brl']:6.0f} R:R={t['rr_ratio']:.1f} WR={t['winrate']:.0f}% PF={t['profit_factor']:.2f} Sc={t['composite_score']:.3f}")
print()
m = r['portfolio_metrics']
print(f"  Capital: R${m['capital']:,.0f} | Posicoes: {m['total_positions']} | Exposicao: R${m['total_exposure_brl']:,.0f} ({m['exposure_pct']}%)")
print(f"  Risco Total: R${m['total_risk_brl']:,.0f} ({m['total_risk_pct']}%) | R:R medio: {m['avg_rr_ratio']} | WR medio: {m['avg_winrate']}%")
