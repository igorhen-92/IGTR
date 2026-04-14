import json, h5py
from datetime import datetime

target_assets = ['ABEV3','B3SA3','BBAS3','BBDC3','BBDC4','BBSE3','BPAC11','BRAP4','BRFS3','BRKM5','CCRO3','CEAB3','ITUB4','MGLU3','PETR4','RENT3','VALE3','WEGE3','YDUQ3']

with h5py.File('src/dashboard/data/hml/market_ticks_base_2Y.hdf5', 'r') as f:
    for ticker in target_assets:
        if ticker in f:
            d = f[ticker][:]
            last = d[-1]
            ts = datetime.fromtimestamp(last['timestamp'])
            c = float(last['close'])
            h = float(last['high'])
            l = float(last['low'])
            v = float(last['volume'])
            print(f"{ticker}: close={c:.2f} high={h:.2f} low={l:.2f} vol={v:.0f} ts={ts}")
        else:
            print(f"{ticker}: NAO ENCONTRADO")
