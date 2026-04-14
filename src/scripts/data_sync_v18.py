import yfinance as yf
import h5py
import pandas as pd
import numpy as np
import os
import datetime
import time

# Universo de 41 Ativos da IGTR
ASSETS = ["ABEV3", "B3SA3", "BBAS3", "BBDC3", "BBDC4", "BBSE3", "BPAC11", "BRAP4", "BRFS3", "BRKM5", "CCRO3", "CEAB3", "CMIG4", "CPFE3", "CPLE6", "CSAN3", "CSNA3", "CYRE3", "EGIE3", "ELET3", "ELET6", "EMBR3", "ENGI11", "EQTL3", "EZTC3", "FLRY3", "GGBR4", "GOAU4", "HAPV3", "HYPE3", "IGTI11", "IRBR3", "JBSS3", "KLBN11", "LREN3", "MGLU3", "PETR4", "RENT3", "VALE3", "WEGE3", "YDUQ3"]
HDF5_PATH = "src/dashboard/data/hml/market_ticks_base_2Y.hdf5"

def sync_all_data():
    print(f"🚀 [DATA-REALITY-SYNC] Iniciando sincronização institucional de 730 dias (D-731 até D-1)...")
    
    os.makedirs(os.path.dirname(HDF5_PATH), exist_ok=True)
    
    # D-1: 2026-03-30 
    end_date = datetime.datetime(2026, 3, 30, 23, 59, 59)
    start_date = end_date - datetime.timedelta(days=730)
    
    print(f"📅 Janela de Auditoria: {start_date.date()} até {end_date.date()}")

    # Modo Omitir Existente (Overwrite)
    with h5py.File(HDF5_PATH, 'w') as f:
        for asset in ASSETS:
            symbol = f"{asset}.SA"
            print(f"📥 Sincronizando {asset} ({symbol})...")
            
            try:
                # Nota: yfinance interval='1h' suporta até 730 dias.
                df = yf.download(symbol, start=start_date, end=end_date, interval="1h", progress=False)
                
                if df.empty:
                    print(f"⚠️ AVISO: Dataset vazio para {asset}. Tentando intervalo Diário.")
                    df = yf.download(symbol, start=start_date, end=end_date, interval="1d", progress=False)
                
                if df.empty:
                    print(f"❌ ERRO: Falha ao obter dados para {asset}.")
                    continue
                
                # Conversão para formato estruturado IGTR
                timestamps = df.index.view(np.int64) // 10**9 # Unix seconds
                prices = df['Close'].values.astype(np.float32)
                volumes = df['Volume'].values.astype(np.float32)
                
                # Criar dataset estruturado
                dt = np.dtype([('timestamp', 'i8'), ('price', 'f4'), ('volume', 'f4')])
                data_arr = np.zeros(len(df), dtype=dt)
                data_arr['timestamp'] = timestamps
                data_arr['price'] = prices
                data_arr['volume'] = volumes
                
                f.create_dataset(asset, data=data_arr, compression="gzip", compression_opts=4)
                print(f"✅ {asset} OK: {len(df)} registros sincronizados.")
                
                # Pequena pausa para evitar bloqueio da API
                time.sleep(0.5)
                
            except Exception as e:
                print(f"❌ ERRO em {asset}: {e}")

    print(f"\n🏆 [FINAL] HDF5 atualizado em: {HDF5_PATH}")

if __name__ == "__main__":
    sync_all_data()
