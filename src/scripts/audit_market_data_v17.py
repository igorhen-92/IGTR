import h5py
import pandas as pd
import numpy as np
from datetime import datetime
import os

# Institutional Rule 15: Auditory Trace
HDF5_PATH = "src/dashboard/data/hml/market_ticks_base_2Y.hdf5"
OUTPUT_PATH = "evidence/asset_integrity_report_v1.7.csv"

def run_market_audit():
    print(f"🔍 [IGTR-AUDIT] Iniciando Auditoria v1.7 na base: {HDF5_PATH}")
    
    if not os.path.exists(HDF5_PATH):
        print(f"❌ [ERROR] Base HDF5 não localizada em: {HDF5_PATH}")
        return

    os.makedirs("evidence", exist_ok=True)
    audit_data = []

    with h5py.File(HDF5_PATH, 'r') as f:
        tickers = list(f.keys())
        print(f"📡 Encontrados {len(tickers)} ativos na base.")

        for ticker in tickers:
            try:
                ds = f[ticker]
                data = ds[:]
                
                if len(data) == 0:
                    audit_data.append({
                        "ticker": ticker,
                        "inicio": "N/A",
                        "fim": "N/A",
                        "candles": 0,
                        "status": "FALHA (VAZIO)"
                    })
                    continue

                # Timestamps are in UTC Unix Seconds (Rule 12)
                timestamps = data['timestamp']
                start_dt = datetime.fromtimestamp(timestamps[0]).isoformat()
                end_dt = datetime.fromtimestamp(timestamps[-1]).isoformat()
                
                # Check for Gaps (Rule 15: > 24h gap threshold for 1H timeframe)
                diffs = np.diff(timestamps)
                max_gap_hours = round(np.max(diffs) / 3600.0, 2) if len(diffs) > 0 else 0
                
                status = "OK"
                if max_gap_hours > 72: # Threshold for critical gap (weekend + a bit)
                    status = "GAP CRÍTICO"
                elif len(data) < 4000: # Heuristic for 2Y of 1H candles (~4300 candles)
                    status = "ALERTA (POUCOS CANDLES)"

                audit_data.append({
                    "ticker": ticker,
                    "inicio": start_dt,
                    "fim": end_dt,
                    "candles": len(data),
                    "max_gap_h": max_gap_hours,
                    "status": status
                })
            except Exception as e:
                print(f"⚠️ [WARN] Erro ao auditar {ticker}: {e}")
                audit_data.append({
                    "ticker": ticker,
                    "status": f"ERRO: {str(e)}"
                })

    df = pd.DataFrame(audit_data)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"✅ [AUDIT] Relatório de Integridade gerado em: {OUTPUT_PATH}")
    
    # Quick Summary for Executive Report
    print("\n🏆 Resumo da Integridade (81+ Ativos):")
    print(f"   Total Auditado: {len(tickers)}")
    print(f"   Status OK:      {len(df[df['status'] == 'OK'])}")
    print(f"   Status ALERTA:  {len(df[df['status'] == 'ALERTA (POUCOS CANDLES)'])}")
    print(f"   Status GAP:     {len(df[df['status'] == 'GAP CRÍTICO'])}")

if __name__ == "__main__":
    run_market_audit()
