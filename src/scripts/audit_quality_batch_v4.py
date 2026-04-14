import h5py
import pandas as pd
import numpy as np
import datetime
import os

H5_PATH = 'src/dashboard/data/hml/market_ticks_base_2Y.hdf5'

def run_quality_batch():
    print("# RELATÓRIO DATAQUALITY BATCH (V4) - HARDENING WAVE 1.2")
    print(f"Data da Auditoria: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    if not os.path.exists(H5_PATH):
        print("❌ BLOQUEADO: HDF5 não encontrado.")
        return

    f = h5py.File(H5_PATH, 'r')
    assets = sorted(list(f.keys()))
    results = []

    # Window context: 700 days, approx 3300 candles for 1H
    TARGET_CANDLES = 3300 

    for a in assets:
        dset = f[a][:]
        df = pd.DataFrame(dset)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
        
        # 1. Completude
        count = len(df)
        completeness = (count / TARGET_CANDLES) * 100
        
        # 2. Gaps (> 4h in business hours approximation)
        # Using 4h to detect full morning/afternoon missing sessions
        diffs = df['timestamp'].diff().dropna()
        gaps = diffs[diffs > pd.Timedelta(hours=4)]
        gaps_count = len(gaps)
        max_gap_hours = gaps.max().total_seconds() / 3600 if not gaps.empty else 0
        
        # 3. Integrity
        integrity = (df['high'] >= df['low']).all()
        ordered = df['timestamp'].is_monotonic_increasing
        
        results.append({
            "ticker": a,
            "count": count,
            "completeness": round(completeness, 1),
            "gaps": gaps_count,
            "max_gap_h": round(max_gap_hours, 1),
            "integrity": "✅" if integrity and ordered else "❌"
        })

    # Output Table
    print("Ativo | Completude % | Gaps | Max Gap (h) | Integridade")
    print("--- | --- | --- | --- | ---")
    for r in results:
        status_c = "✅" if r['completeness'] >= 95 else "⚠️"
        print(f"{r['ticker']} | {r['completeness']}% {status_c} | {r['gaps']} | {r['max_gap_h']}h | {r['integrity']}")

    # Summary
    df_res = pd.DataFrame(results)
    print("\n## RESUMO CONSOLIDADO")
    print(f"- **Média de Completude:** {df_res['completeness'].mean():.1f}%")
    print(f"- **Total de Ativos com Gaps:** {len(df_res[df_res['gaps'] > 0])}")
    print(f"- **Ativos 100% de Integridade:** {len(df_res[df_res['integrity'] == '✅'])} / {len(assets)}")

    f.close()

if __name__ == "__main__":
    run_quality_batch()
