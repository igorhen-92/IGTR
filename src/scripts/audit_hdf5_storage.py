import h5py
import os
import pandas as pd
from datetime import datetime

def audit_hdf5():
    h5_path = r'C:\Projetos\IGTR\src\dashboard\data\market_ticks_base_2Y.hdf5'
    print(f"--- HDF5 AUDIT: {h5_path} ---")
    
    if not os.path.exists(h5_path):
        print(f"ERROR: File not found at {h5_path}")
        return

    file_size = os.path.getsize(h5_path) / (1024 * 1024)
    print(f"File Size: {file_size:.2f} MB")

    try:
        # Using pandas to read the HDF5 metadata if it's a pandas-style HDFStore
        # Otherwise falling back to low-level h5py
        try:
            with pd.HDFStore(h5_path, mode='r') as store:
                keys = store.keys()
                print(f"Total Groups/Keys: {len(keys)}")
                
                tickers = []
                sample_data = None
                
                for key in keys:
                    # Logic assumes tickers are keys or part of keys
                    ticker = key.strip('/')
                    tickers.append(ticker)
                    if sample_data is None:
                        sample_data = store[key]
                
                print(f"Assets Found: {len(tickers)}")
                print(f"Sample Tickers: {tickers[:10]}")
                
                if sample_data is not None:
                    print("\n--- DATA SAMPLE (First Asset) ---")
                    print(sample_data.head())
                    print(f"Columns: {list(sample_data.columns)}")
                    print(f"Index Type: {type(sample_data.index)}")
                    
                    # Date Range
                    # Assuming index is datetime
                    min_date = sample_data.index.min()
                    max_date = sample_data.index.max()
                    print(f"Sample Date Range: {min_date} to {max_date}")
                    
        except Exception as e:
            print(f"Pandas HDFStore failed: {e}. Trying raw h5py...")
            with h5py.File(h5_path, 'r') as f:
                def print_keys(name, obj):
                    if isinstance(obj, h5py.Dataset):
                        print(f"Dataset: {name} | Shape: {obj.shape}")
                f.visititems(print_keys)

    except Exception as e:
        print(f"CRITICAL ERROR auditing HDF5: {e}")

if __name__ == "__main__":
    audit_hdf5()
