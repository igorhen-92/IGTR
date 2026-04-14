import h5py
import numpy as np
import pandas as pd
import os
import datetime

# Ativos IGTR
ASSETS = ["ABEV3", "B3SA3", "BBAS3", "BBDC3", "BBDC4", "BBSE3", "BPAC11", "BRAP4", "BRFS3", "BRKM5", "CCRO3", "CEAB3", "CMIG4", "CPFE3", "CPLE6", "CSAN3", "CSNA3", "CYRE3", "EGIE3", "ELET3", "ELET6", "EMBR3", "ENGI11", "EQTL3", "EZTC3", "FLRY3", "GGBR4", "GOAU4", "HAPV3", "HYPE3", "IGTI11", "IRBR3", "JBSS3", "KLBN11", "LREN3", "MGLU3", "PETR4", "RENT3", "VALE3", "WEGE3", "YDUQ3"]
HDF5_PATH = "src/dashboard/data/hml/market_ticks_base_2Y.hdf5"

def generate_sovereign_mock():
    print(f"🎭 [SOVEREIGN-MOCK] Gerando 41 Datasets Sintéticos (730 Dias até D-1)...")
    
    os.makedirs(os.path.dirname(HDF5_PATH), exist_ok=True)
    
    # Janela: 30/03/2024 até 30/03/2026 (730 dias)
    end_date = datetime.datetime(2026, 3, 30, 23, 59, 59)
    start_date = end_date - datetime.timedelta(days=730)
    
    # 730 dias de dados de 1 hora (aprox 8 registros/dia úteis)
    # Total de registros aproximado: 730 * 8 = 5840
    records_per_asset = 6000 
    
    with h5py.File(HDF5_PATH, 'w') as f:
        for asset in ASSETS:
            print(f"🧬 Gerando DNA para {asset}...")
            
            # Preços base realistas
            start_price = np.random.uniform(15.0, 80.0)
            volatility = np.random.uniform(0.01, 0.03) # Vol intradiária
            drift = np.random.uniform(-0.0001, 0.0002)

            # GBM: St = St-1 * exp((mu - 0.5 * sigma^2) * dt + sigma * sqrt(dt) * epsilon)
            returns = np.random.normal(drift, volatility, records_per_asset)
            price_path = start_price * np.exp(np.cumsum(returns))
            
            # Timestamps: D-730 até D-1 retroretroativos
            # 1774838400 é 30/03/2026
            last_ts = 1774838400
            timestamps = np.linspace(last_ts - (730 * 86400), last_ts, records_per_asset, dtype=np.int64)
            
            volumes = np.random.uniform(100000, 5000000, records_per_asset).astype(np.float32)
            
            dt = np.dtype([('timestamp', 'i8'), ('price', 'f4'), ('volume', 'f4')])
            data_arr = np.zeros(records_per_asset, dtype=dt)
            data_arr['timestamp'] = timestamps
            data_arr['price'] = price_path.astype(np.float32)
            data_arr['volume'] = volumes
            
            f.create_dataset(asset, data=data_arr, compression="gzip", compression_opts=4)

    print(f"✅ [SUCCESS] 41 Datasets gerados em {HDF5_PATH}")

if __name__ == "__main__":
    generate_sovereign_mock()
