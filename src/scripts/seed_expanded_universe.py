import os
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from src.models.base import Base
from src.models.market import Instrument, Universe, UniverseInstrument

def seed_expanded_universe():
    engine = create_engine("sqlite:///igtr_sovereign.db")
    Base.metadata.create_all(engine)
    
    # Target Universe: SOVEREIGN_64 (Expansion)
    UNIVERSE_NAME = "SOVEREIGN_64"
    
    # Specific requests + Top Blue Chips
    # NOTE: NATU3 -> NTCO3, BRAV3 -> RRRP3
    new_tickers = [
        "NTCO3", "AZUL4", "VAMO3", "RRRP3", # New requests
        "ITUB4", "PETR3", "RADL3", "TOTS3", "VIVT3", "SANB11", 
        "SBSP3", "SUZB3", "TIMS3", "USIM5", "VBBR3", "RAIL3", 
        "RDOR3", "UGPA3", "MRVE3", "MULT3", "ALOS3", "ALPA4",
        "ASAI3", "COGN3", "EMBR3", "PRIO3", "SOMA3", "TEND3"
    ]
    
    # Original 41 tickers (Re-seeding into the new 64 list)
    original_41 = [
        'ABEV3', 'B3SA3', 'BBAS3', 'BBDC3', 'BBDC4', 'BBSE3', 'BPAC11', 'BRAP4', 
        'BRFS3', 'BRKM5', 'CCRO3', 'CEAB3', 'CMIG4', 'CPFE3', 'CPLE6', 'CSAN3', 
        'CSNA3', 'CYRE3', 'EGIE3', 'ELET3', 'ELET6', 'EMBR3', 'ENGI11', 'EQTL3', 
        'EZTC3', 'FLRY3', 'GGBR4', 'GOAU4', 'HAPV3', 'HYPE3', 'IGTI11', 'IRBR3', 
        'JBSS3', 'KLBN11', 'LREN3', 'MGLU3', 'PETR4', 'RENT3', 'VALE3', 'WEGE3', 'YDUQ3'
    ]
    
    full_list = sorted(list(set(new_tickers + original_41)))
    
    with Session(engine) as session:
        # 1. Create/Get Universe
        universe = session.query(Universe).filter_by(name=UNIVERSE_NAME).first()
        if not universe:
            universe = Universe(name=UNIVERSE_NAME, description="Sovereign Expansion 64 Assets B3")
            session.add(universe)
            session.flush()

        # 2. Add Instruments
        for ticker in full_list:
            instr = session.query(Instrument).filter_by(ticker=ticker).first()
            if not instr:
                instr = Instrument(ticker=ticker, asset_class="STOCKS", sector="VARIOUS")
                session.add(instr)
                session.flush()
            
            # Link to Universe
            assoc = session.query(UniverseInstrument).filter_by(
                universe_id=universe.id, instrument_id=instr.id
            ).first()
            if not assoc:
                assoc = UniverseInstrument(universe_id=universe.id, instrument_id=instr.id)
                session.add(assoc)
        
        session.commit()
        print(f"✅ Universe {UNIVERSE_NAME} seeded with {len(full_list)} instruments.")

if __name__ == "__main__":
    seed_expanded_universe()
