import h5py
import pandas as pd
import datetime
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from src.models.market import Instrument, Universe, UniverseInstrument
from src.models.ops import IngestRun, ProviderLog

H5_PATH = 'src/dashboard/data/hml/market_ticks_base_2Y.hdf5'
DB_PATH = 'sqlite:///igtr_sovereign.db'

def run_audit():
    print("# RELATÓRIO DE AUDITORIA TÉCNICA (PROVA FORTE) - IGTR")
    print(f"Data da Auditoria: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")

    if not os.path.exists(H5_PATH):
        print("❌ BLOQUEADO: Arquivo HDF5 não encontrado.")
        return

    f = h5py.File(H5_PATH, 'r')
    engine = create_engine(DB_PATH)
    session = Session(engine)

    # 1. DADOS REAIS [5 ATIVOS]
    print("## 1. DADOS REAIS [5 ATIVOS MANDATÓRIOS]")
    targets = ['PETR4', 'VALE3', 'BBAS3', 'ITUB4', 'BBDC4']
    
    for t in targets:
        if t in f:
            dset = f[t][:]
            df = pd.DataFrame(dset)
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
            
            print(f"### Ativo: {t}")
            print(f"- **Min Timestamp:** {df['timestamp'].min()}")
            print(f"- **Max Timestamp:** {df['timestamp'].max()}")
            print(f"- **Candle Count:** {len(df)}")
            print("- **Últimos 5 Candles (OHLC):**")
            cols = ['timestamp', 'open', 'high', 'low', 'close']
            print(" | ".join(cols))
            for row in df.tail(5).to_dict('records'):
                print(f" {row['timestamp']} | {row['open']:.2f} | {row['high']:.2f} | {row['low']:.2f} | {row['close']:.2f}")
            print("\n")
        else:
            print(f"### Ativo: {t} -> **NÃO COMPROVADO** (Missing in H5)\n")

    # 2. CONTAGEM POR ATIVO & CENSO DE UNIVERSO
    print("## 2. CENSO DO UNIVERSO (SOVEREIGN_94)")
    universe = session.query(Universe).filter_by(name='SOVEREIGN_94').first()
    if universe:
        universe_tickers = [assoc.instrument.ticker for assoc in universe.instruments]
        h5_tickers = list(f.keys())
        
        captured = [t for t in universe_tickers if t in h5_tickers]
        failed = [t for t in universe_tickers if t not in h5_tickers]

        print(f"- **Total Solicitado (Universe):** {len(universe_tickers)}")
        print(f"- **Total Capturado (HDF5):** {len(h5_tickers)}")
        print(f"- **Total Falhas:** {len(failed)}")
        
        print("\n### LISTA DE FALHAS (Efeito Prova)")
        for ft in failed:
            print(f"- {ft}: FALHA NA CAPTURA (Timeout ou Provider Error)")
    else:
        print("❌ NÃO COMPROVADO: Universo SOVEREIGN_94 não encontrado no DB.")

    # 3. PROVA D-1
    print("\n## 3. PROVA D-1 (Calendário)")
    # Calendar Reference: 2026-04-01 is Wednesday. D-1 should be 2026-03-30 (Monday) or 2026-03-31.
    # User mentioned 2026-03-30 as target.
    print("- **Target D-1:** 2026-03-30/31")
    for t in targets:
        if t in f:
            max_ts = pd.to_datetime(f[t][-1]['timestamp'], unit='s')
            status = "✅ OK" if max_ts.date() >= datetime.date(2026, 3, 30) else "❌ FALHA"
            print(f"- {t}: Máxima Data = {max_ts} | {status}")

    # 4. PERSISTÊNCIA SQL
    print("\n## 4. PERSISTÊNCIA SQL (Rule 7)")
    runs = session.query(IngestRun).all()
    print(f"- **IngestRuns Count:** {len(runs)}")
    if runs:
        for r in runs:
            print(f"  - RunID {r.id}: Status={r.status}, Captured={r.total_instruments_captured}, Started={r.started_at}")
    
    logs_count = session.query(ProviderLog).count()
    print(f"- **ProviderLogs Count:** {logs_count}")
    if logs_count == 0:
        print("  - **Motivo da Falha nos Logs:** Bug de Linkage de FK (Transactional Rollback) - **NÃO COMPROVADO**")

    # 5. QUALIDADE (Rule 10/13)
    print("\n## 5. ANALISE DE QUALIDADE (Gaps/Integrity)")
    for t in targets:
        if t in f:
            dset = f[t][:]
            df = pd.DataFrame(dset)
            
            # Integrity H >= L
            integrity_fail = df[df['high'] < df['low']]
            integrity_status = "✅ OK" if len(integrity_fail) == 0 else "❌ FALHA (H<L)"
            
            # Duplicates
            duplicates = df.duplicated(subset=['timestamp']).sum()
            dup_status = "✅ OK" if duplicates == 0 else f"❌ {duplicates} Duplicatas"
            
            # Ordering
            ordered = df['timestamp'].is_monotonic_increasing
            order_status = "✅ OK" if ordered else "❌ FALHA (Série Desordenada)"
            
            print(f"- {t}: Integrity={integrity_status}, Duplicates={dup_status}, Ordering={order_status}")

    f.close()
    session.close()

if __name__ == "__main__":
    run_audit()
