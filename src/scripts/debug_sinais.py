import pandas as pd
from datetime import datetime
from src.services.universal.sinais_pro import SinaisPro
from src.core.contracts_v2 import SystemMetadata

metadata = SystemMetadata(audit_id="TEST", owner="TEST", engine_version="1.0", environment="dev")
sp = SinaisPro(metadata=metadata)

asset = "B3SA3"
dates = pd.date_range(end=datetime.now(), periods=100, freq='h')
base_prices = [10.0 + i*0.01 for i in range(100)]
df = pd.DataFrame({
    'timestamp': dates.astype(int) // 10**9,
    'open': base_prices,
    'high': [p + 0.1 for p in base_prices],
    'low': [p - 0.1 for p in base_prices],
    'close': [p + 0.05 for p in base_prices],
    'volume': [1000 for _ in range(100)],
    'instrument_id': [asset for _ in range(100)]
})

# Force DONCH
df.iloc[-1, df.columns.get_loc('close')] = 50.0 
df.iloc[-1, df.columns.get_loc('high')] = 50.1
df.iloc[-1, df.columns.get_loc('open')] = 49.0

bars = df.to_dict('records')
signals = sp.detect_signals(bars)
print(f"Detected Signals: {len(signals)}")
if signals:
    print(f"First Signal: {signals[0]}")
else:
    # Debug WHY
    df_calc = pd.DataFrame(bars)
    df_calc['h_high'] = df_calc['high'].rolling(20).max().shift(1)
    print(f"Last Close: {df_calc['close'].iloc[-1]}")
    print(f"Last H_High: {df_calc['h_high'].iloc[-1]}")
