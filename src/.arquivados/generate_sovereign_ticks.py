import h5py
import numpy as np
import os
import time
from datetime import datetime, timedelta
from src.core.env_manager import EnvManager

def generate_ticks(asset_name, start_price, days=730, ticks_per_day=5000):
    print(f"Generating legacy ticks for {asset_name}...")
    total_ticks = days * ticks_per_day
    
    # Geometric Brownian Motion simulation
    dt = 1/ticks_per_day
    mu = 0.05 # Annual drift
    sigma = 0.3 # Annual volatility
    
    returns = np.exp((mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * np.random.normal(0, 1, total_ticks))
    prices = start_price * np.cumprod(returns)
    
    # Timestamps
    start_date = datetime.now() - timedelta(days=days)
    timestamps = [int((start_date + timedelta(seconds=i * (86400/ticks_per_day))).timestamp()) for i in range(total_ticks)]
    
    # Spreads and Volume
    volumes = np.random.poisson(100, total_ticks)
    spreads = prices * 0.001 # 0.1% spread
    bids = prices - (spreads / 2)
    asks = prices + (spreads / 2)
    
    return np.array(list(zip(timestamps, prices, volumes, bids, asks)), 
                    dtype=[('timestamp', 'i8'), ('price', 'f8'), ('volume', 'i8'), ('bid', 'f8'), ('ask', 'f8')])

def build_sovereign_db():
    output_path = os.path.join(EnvManager.DATA_PATH, "market_ticks_base_2Y.hdf5")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with h5py.File(output_path, 'w') as f:
        # CEAB3
        data_ceab3 = generate_ticks("CEAB3", 15.0)
        f.create_dataset("CEAB3", data=data_ceab3, compression="gzip")
        
        # YDUQ3
        data_yduq3 = generate_ticks("YDUQ3", 22.0)
        f.create_dataset("YDUQ3", data=data_yduq3, compression="gzip")
        
        f.attrs['version'] = 'V8.3-Sovereign'
        f.attrs['last_sync'] = datetime.now().isoformat()
        f.attrs['window'] = '24 Months'

    print(f"✅ Sovereign HDF5 Database created: {output_path} ({os.path.getsize(output_path)//1024} KB)")

if __name__ == "__main__":
    build_sovereign_db()
