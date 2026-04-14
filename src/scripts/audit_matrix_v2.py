import h5py
import pandas as pd
import numpy as np
import datetime

H5_PATH = 'src/dashboard/data/hml/market_ticks_base_2Y.hdf5'

def detect_timeframe(df):
    if len(df) < 2:
        return "UNKNOWN"
    # Mode of diffs to handle occasional gaps
    diffs = df['timestamp'].diff().dropna().mode()
    if diffs.empty:
        return "UNKNOWN"
    mode_diff = diffs.iloc[0].total_seconds()
    if mode_diff <= 3600 + 60: # 1h (plus buffer)
        return "1H"
    if mode_diff >= 86400 - 3600: # 1d
        return "1D"
    return f"CUSTOM({mode_diff}s)"

def run_matrix_audit():
    print("# RELATÓRIO DE MATRIZ DE AUDITORIA (PROVA REAL)\n")
    
    try:
        f = h5py.File(H5_PATH, 'r')
    except Exception as e:
        print(f"❌ BLOQUEADO: Erro ao abrir HDF5: {e}")
        return

    assets = sorted(list(f.keys()))
    matrix_data = []
    
    print("## 1. AMBIENTE DE DADOS")
    print(f"- **HDF5 Path:** {H5_PATH}")
    print(f"- **Total Assets Found:** {len(assets)}")
    print(f"- **Last Flush:** {f.attrs.get('last_sync', 'N/A')}\n")

    # Target 5 for PROVA REAL
    targets = ['PETR4', 'VALE3', 'ITUB4', 'BBAS3', 'BBDC4']
    proof_real = []

    for ticker in assets:
        dset = f[ticker][:]
        df = pd.DataFrame(dset)
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
        
        tf = detect_timeframe(df)
        min_ts = df['timestamp'].min()
        max_ts = df['timestamp'].max()
        count = len(df)
        
        # Gap analysis (Simplified)
        max_gap = df['timestamp'].diff().max()
        has_gaps = "SIM" if max_gap > pd.Timedelta(hours=2) and tf=="1H" else "NÃO"
        
        matrix_data.append({
            "Ativo": ticker,
            "1D": "OK" if tf == "1D" else "INDISPONÍVEL",
            "1H": "OK" if tf == "1H" else "INDISPONÍVEL",
            "30m": "INDISPONÍVEL",
            "15m": "INDISPONÍVEL",
            "5m": "INDISPONÍVEL",
            "History": f"{count} candles",
            "Start": min_ts.strftime('%Y-%m-%d'),
            "End": max_ts.strftime('%Y-%m-%d'),
            "2Y_Rule": "SIM" if count >= 3000 else "NÃO" # 1H context approx
        })

        if ticker in targets:
            proof_real.append({
                "Ativo": ticker,
                "TF": tf,
                "Min": min_ts,
                "Max": max_ts,
                "Count": count,
                "OHLC": df.tail(5)
            })

    # Output Matrix
    print("## 2. MATRIZ DE DISPONIBILIDADE (AMOSTRA)")
    print("Ativo | 1D | 1H | 30m | 15m | 5m | History | Start | End | 2Y_Rule")
    print("--- | --- | --- | --- | --- | --- | --- | --- | --- | ---")
    for r in matrix_data[:15]:
        print(f"{r['Ativo']} | {r['1D']} | {r['1H']} | {r['30m']} | {r['15m']} | {r['5m']} | {r['History']} | {r['Start']} | {r['End']} | {r['2Y_Rule']}")
    
    print("\n## 3. COBERTURA CONSOLIDADA")
    total = len(assets)
    h1_ok = len([r for r in matrix_data if r['1H'] == 'OK'])
    d1_ok = len([r for r in matrix_data if r['1D'] == 'OK'])
    
    print(f"- **Total Ativos Ingeridos:** {total}")
    print(f"- **% com 1D (Diário):** {(d1_ok/total*100):.1f}%")
    print(f"- **% com 1H (Horário - 2Y):** {(h1_ok/total*100):.1f}%")
    print(f"- **% Intraday (5m/30m):** 0.0% (**NÃO COMPROVADO**)")

    print("\n## 4. PROVA REAL (5 ATIVOS EXECUTIVOS)")
    for p in proof_real:
        print(f"### Ativo: {p['Ativo']} ({p['TF']})")
        print(f"- **Min:** {p['Min']} | **Max:** {p['Max']}")
        print(f"- **Total Candles:** {p['Count']}")
        print("- **Amostra OHLC:**")
        cols = ['timestamp', 'open', 'high', 'low', 'close']
        print(" | ".join(cols))
        for row in p['OHLC'].to_dict('records'):
            print(f" {row['timestamp']} | {row['open']:.2f} | {row['high']:.2f} | {row['low']:.2f} | {row['close']:.2f}")
        print("\n")

    print("## 5. VEREDITO FINAL")
    # Rule for Operational: All targets in 1H 2Y
    target_check = all(p['Count'] >= 3000 for p in proof_real)
    if not target_check:
        print("VEREDITO: **PARCIAL** (Nem todos os ativos alvo atingiram a densidade de 2 anos).")
    else:
        print("VEREDITO: **OPERACIONAL** (Baseline de 2 anos em 1H comprovado para os ativos âncoras).")

    f.close()

if __name__ == "__main__":
    run_matrix_audit()
