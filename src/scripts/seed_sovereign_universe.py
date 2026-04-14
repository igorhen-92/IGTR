from src.models.market import Market, Instrument, Universe, UniverseInstrument
from src.models.base import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
import os

# 41 Assets from IGTR Sovereign Blueprint
ASSETS = [
    "ABEV3", "B3SA3", "BBAS3", "BBDC3", "BBDC4", "BBSE3", "BPAC11", "BRAP4", "BRFS3", "BRKM5",
    "CCRO3", "CEAB3", "CMIG4", "CPFE3", "CPLE6", "CSAN3", "CSNA3", "CYRE3", "EGIE3", "ELET3",
    "ELET6", "EMBR3", "ENGI11", "EQTL3", "EZTC3", "FLRY3", "GGBR4", "GOAU4", "HAPV3", "HYPE3",
    "IGTI11", "IRBR3", "JBSS3", "KLBN11", "LREN3", "MGLU3", "PETR4", "RENT3", "VALE3", "WEGE3", "YDUQ3"
]

def seed_universe():
    # Use the default SQLite for testing/HML
    engine = create_engine("sqlite:///igtr_sovereign.db")
    Base.metadata.create_all(engine)
    
    with Session(engine) as session:
        # 1. Create B3 Market
        b3_market = session.query(Market).filter_by(code="BVMF").first()
        if not b3_market:
            b3_market = Market(name="B3 - Brasil Bolsa Balcão", code="BVMF", timezone="America/Sao_Paulo")
            session.add(b3_market)
            session.commit()
            
        # 2. Create Sovereign Universe
        universe = session.query(Universe).filter_by(name="SOVEREIGN_41").first()
        if not universe:
            universe = Universe(name="SOVEREIGN_41", description="Canonical Institutional Universe - 41 Assets")
            session.add(universe)
            session.commit()
            
        # 3. Add Instruments (Enriched for Rule 1)
        # In a real sync, we'd fetch this from a metadata provider.
        # For now, we seed a few known ones and mark others as 'General'.
        metadata_map = {
            "PETR4": ("Energy", "Oil & Gas"),
            "VALE3": ("Materials", "Mining"),
            "ITUB4": ("Financials", "Banks"),
            "BBDC4": ("Financials", "Banks"),
            "ABEV3": ("Consumer Staples", "Beverages"),
            "WEGE3": ("Industrials", "Electrical Equipment"),
            "MGLU3": ("Consumer Discretionary", "Retail")
        }

        for ticker in ASSETS:
            instr = session.query(Instrument).filter_by(ticker=ticker).first()
            sector, industry = metadata_map.get(ticker, ("General", "Institutional-41"))
            
            if not instr:
                print(f"[SEED] Adding {ticker} to instruments...")
                instr = Instrument(
                    ticker=ticker, 
                    name=f"{ticker} Common/Pref", 
                    asset_class="STOCKS", 
                    market_id=b3_market.id,
                    sector=sector,
                    industry=industry
                )
                session.add(instr)
                session.flush()
            else:
                # Update existing (Rule 1 Consolidation)
                instr.sector = sector
                instr.industry = industry
                
            # Associate with Universe
            assoc = session.query(UniverseInstrument).filter_by(universe_id=universe.id, instrument_id=instr.id).first()
            if not assoc:
                print(f"[SEED] Linking {ticker} to SOVEREIGN_41...")
                assoc = UniverseInstrument(universe_id=universe.id, instrument_id=instr.id)
                session.add(assoc)
                
        session.commit()
        print("[SUCCESS] Sovereign Universe seeded successfully.")

if __name__ == "__main__":
    seed_universe()
