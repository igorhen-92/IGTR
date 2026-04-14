import pandas as pd
import h5py
import os
import json
from tqdm import tqdm
from datetime import datetime
from src.services.universal.entrada_pro_v2 import EntradaProV2
from src.services.universal.contexto_pro_v2 import ContextoProV2
from src.services.universal.avaliador_pro_v2 import AvaliadorProV2

# CONFIG
HDF5_PATH = 'hml/market_ticks_base_2Y.hdf5'
OUTPUT_JSON = 'src/dashboard/data/hml/setups_wave1_raw.json'
SYMBOLS = ['CEAB3', 'YDUQ3'] # POC Ativos

def run_institutional_backtest():
    if not os.path.exists(HDF5_PATH):
        print(f"❌ Market data not found at {HDF5_PATH}")
        return

    all_setups = []
    avaliador = AvaliadorProV2()
    
    with h5py.File(HDF5_PATH, 'r') as f:
        for symbol in SYMBOLS:
            print(f"📦 Processing {symbol} (Institutional Grade)...")
            data = f[symbol][:] 
            ticks = pd.DataFrame(data)
            ticks['dt'] = pd.to_datetime(ticks['timestamp'], unit='s')
            ticks.set_index('dt', inplace=True)
            
            # Resample 5min (Padrão Institucional)
            df = ticks['price'].resample('5min').ohlc()
            df['volume'] = ticks['volume'].resample('5min').sum()
            df.dropna(inplace=True)
            df.reset_index(inplace=True)
            
            # Motores
            entrada_engine = EntradaProV2(df)
            contexto_engine = ContextoProV2(df)
            
            for i in tqdm(range(50, len(df))): # Buffer inicial para indicadores
                # 1. SINAL
                signals = entrada_engine.detect_all(i)
                if not signals: continue
                
                # 2. CONTEXTO (Pós-Sinal, conforme solicitado pela diretoria)
                ctx = contexto_engine.get_context(i)
                
                for sig in signals:
                    # 3. AVALIADOR (Gate Final)
                    res = avaliador.avaliar(sig['metodo'], sig['direction'], ctx)
                    
                    if not res.permitir: continue
                    
                    # 4. Cálculo de PnL Estimado (Simulação Wave 1/2)
                    # KPI: Profit/Trade > R$ 100
                    # Para simplificar na Wave 1: Assume-se saída no próximo sinal ou 5 bars
                    # Na Wave 3/4 usaremos o ExitManagerPro real
                    exit_idx = min(i + 5, len(df)-1)
                    exit_price = df.iloc[exit_idx]['close']
                    profit_raw = (exit_price - sig['entry']) * sig['direction']
                    
                    # Normalização para Lote de 1000 ações (Superior a corretoras)
                    profit_brl = profit_raw * 1000 
                    
                    setup_id = f"W2_{symbol}_{sig['metodo']}_{sig['direction']}_{i}"
                    setup = {
                        "id": setup_id,
                        "ativo": symbol,
                        "metodo": sig['metodo'],
                        "direcao": "BUY" if sig['direction'] == 1 else "SELL",
                        "entrada": float(sig['entry']),
                        "stop": float(sig['stop']),
                        "score_ajustado": res.score_ajustado,
                        "size_mult": res.size_mult,
                        "regime": ctx.regime_id,
                        "profit_brl": round(profit_brl, 2),
                        "timestamp": df.iloc[i]['dt'].isoformat(),
                        "wave": "2.0",
                        "status": "APPROVED",
                        "detalhe": res.detalhe
                    }
                    all_setups.append(setup)

    # Salvar resultados
    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as fs:
        json.dump(all_setups, fs, indent=4)
    
    print(f"✅ Backtest Finalizado. {len(all_setups)} Setups Aprovados pela Wave 2.")

if __name__ == "__main__":
    run_institutional_backtest()
