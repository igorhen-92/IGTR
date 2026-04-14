import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Import from current project
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.models.market import Market, Instrument

def setup():
    db_url = os.getenv("DATABASE_URL")
    engine = create_engine(db_url)
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        # 1. Ensure B3 Market exists
        market = session.query(Market).filter_by(code="B3").first()
        if not market:
            market = Market(name="B3", code="B3")
            session.add(market)
            session.flush()
            print("[+] Created Market B3")

        # 2. Ensure Tickers exist
        for ticker in ["PETR4", "VALE3"]:
            instr = session.query(Instrument).filter_by(ticker=ticker).first()
            if not instr:
                instr = Instrument(
                    ticker=ticker,
                    name=ticker,
                    asset_class="STOCKS",
                    market_id=market.id
                )
                session.add(instr)
                print(f"[+] Created Instrument {ticker}")
        
        session.commit()
    except Exception as e:
        session.rollback()
        print(f"[-] Setup failed: {e}")
    finally:
        session.close()

if __name__ == "__main__":
    setup()
