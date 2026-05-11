import os

with open('src/core/wave1_p3_pilot.py', 'r') as f:
    content = f.read()

new_fetch = """
def fetch_b3_data(session, ticker: str) -> pd.DataFrame:
    \"\"\"Busca dados reais da B3 do Postgres\"\"\"
    instrument = session.query(Instrument).filter_by(ticker=ticker).first()
    if not instrument:
        raise ValueError(f"Ativo {ticker} não encontrado na base B3 local.")
        
    bars = session.query(MarketBar).filter_by(instrument_id=instrument.id, timeframe="1D").order_by(MarketBar.time.asc()).all()
    if not bars:
        bars = session.query(MarketBar).filter_by(instrument_id=instrument.id, timeframe="D").order_by(MarketBar.time.asc()).all()
        
    if not bars:
        print(f"[!] DADOS INSUFICIENTES para {ticker} no schema market.market_bars.")
        return None, instrument.id
        
    df = pd.DataFrame([{
        "time": b.time,
        "open": float(b.open),
        "high": float(b.high),
        "low": float(b.low),
        "close": float(b.close),
        "volume": float(b.volume)
    } for b in bars])
    df.set_index("time", inplace=True)
    return df, instrument.id
"""

new_run = """
def run_p3_pilot():
    print("--- IGTR WAVE 1 P3: REAL TRADE LIST & BACKTEST ---")
    
    with db.get_session() as session:
        ticker = "PETR4"
        print(f"[*] Buscando dados B3 reais para {ticker}...")
        df_bars, instr_id = fetch_b3_data(session, ticker)
        
        # 1. Base Setup Creation
        prod = SetupProduct(ticker_base=ticker)
        session.add(prod)
        session.flush()
        
        stype = SetupType(product_id=prod.product_id, logical_name="SMA Crossover P3")
        session.add(stype)
        session.flush()
        
        inst = SetupInstance(type_id=stype.type_id)
        session.add(inst)
        session.flush()
        
        fast_period = 10
        slow_period = 50
        
        if df_bars is None:
            ver = SetupVersion(
                instance_id=inst.instance_id, 
                parameters_jsonb={"fast_sma": fast_period, "slow_sma": slow_period},
                status=SetupState.FROZEN
            )
            session.add(ver)
            session.flush()
            Wave1TransitionEnforcer.force_transition(session, ver, SetupState.FROZEN, "DATA_INSUFFICIENT", "p3_auto", None)
            session.commit()
            print("[+] P3 BLOQUEADO POR DADOS INSUFICIENTES.")
            return

        print(f"[+] Obtidos {len(df_bars)} candles Diários.")
"""

# Very simple replacement strategy:
content = content.replace("def fetch_b3_data(session, ticker: str) -> pd.DataFrame:", "def fetch_b3_data(session, ticker: str):", 1)

import re
content = re.sub(r'def fetch_b3_data.*?return df, instrument.id', new_fetch.strip(), content, flags=re.DOTALL)
content = re.sub(r'def run_p3_pilot\(\):.*?print\(f"\[\+\] Obtidos \{len\(df_bars\)\} candles Diários\."\)', new_run.strip(), content, flags=re.DOTALL)


with open('src/core/wave1_p3_pilot.py', 'w') as f:
    f.write(content)
