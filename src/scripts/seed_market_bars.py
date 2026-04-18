import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.core.database_manager import SovereignDatabaseManager
from src.models.market import Instrument
from src.models.market_data import MarketBar

def seed_market():
    db = SovereignDatabaseManager()
    session = db.get_session()
    
    # 1. Garantir que os instrumentos existem
    tickers = ["CEAB3", "BRAV3", "VAMOS3", "YDUQ3", "PETR4", "VALE3", "BBAS3", "ITUB4", "WEGE3", "RENT3", "MGLU3", "AZUL4", "B3SA3"]
    
    now = datetime.now()
    
    # Precos base para coincidir com o seed de sinais
    price_map = {
        "CEAB3": 11.50, "BRAV3": 22.80, "VAMOS3": 7.90, "YDUQ3": 12.40,
        "PETR4": 38.50, "VALE3": 58.20, "BBAS3": 28.10, "ITUB4": 32.50,
        "WEGE3": 45.00, "RENT3": 38.80, "MGLU3": 8.50, "AZUL4": 5.20, "B3SA3": 12.30
    }
    
    print(f"[SEED] Populando market_bars para {len(tickers)} ativos...")
    
    for t in tickers:
        inst = session.query(Instrument).filter_by(ticker=t).first()
        if not inst:
            inst = Instrument(ticker=t, name=t, asset_class="STOCKS", market_id=1)
            session.add(inst)
            session.flush()
            
        price = price_map.get(t, 20.0)
        bar = MarketBar(
            instrument_id=inst.id,
            time=now,
            timeframe="1h",
            open=price,
            high=price * 1.01,
            low=price * 0.99,
            close=price,
            volume=1000000,
            source="seed_proof"
        )
        session.add(bar)
        
    session.commit()
    print(f"[OK] {len(tickers)} barras de mercado inseridas.")
    session.close()

if __name__ == "__main__":
    seed_market()
