import h5py
import os
from datetime import datetime

def fast_audit():
    h5_path = r'C:\Projetos\IGTR\src\dashboard\data\market_ticks_base_2Y.hdf5'
    if not os.path.exists(h5_path):
        print("HDF5 NOT FOUND.")
        return
        
    size = os.path.getsize(h5_path) / (1024*1024)
    print(f"File Size: {size:.2f} MB")
    
    with h5py.File(h5_path, 'r') as f:
        keys = list(f.keys())
        print(f"Total Assets (Keys): {len(keys)}")
        print(f"Tickers found: {keys[:15]} ...")
        
        valid = 0
        total_rows = 0
        
        # Analyze the first valid asset deeply
        first_asset = None
        
        for k in keys:
            ds = f[k]
            if ds.shape[0] > 0:
                valid += 1
                total_rows += ds.shape[0]
                if not first_asset and 'timestamp' in ds.dtype.names:
                    first_asset = k
                    print(f"\n--- DEEP INSPECTION: {first_asset} ---")
                    print(f"Shape: {ds.shape}")
                    print(f"DType: {ds.dtype.names}")
                    
                    min_ts = datetime.fromtimestamp(ds['timestamp'][0]).strftime('%Y-%m-%d %H:%M:%S')
                    max_ts = datetime.fromtimestamp(ds['timestamp'][-1]).strftime('%Y-%m-%d %H:%M:%S')
                    print(f"Time Range: {min_ts} to {max_ts}")
                    
                    df_sample = ds[:1]
                    print(f"Sample Row 0: {df_sample}")

        print(f"\n--- SUMMARY ---")
        print(f"Assets with data: {valid}/{len(keys)}")
        print(f"Total historical rows (across all assets): {total_rows}")

if __name__ == "__main__":
    fast_audit()
