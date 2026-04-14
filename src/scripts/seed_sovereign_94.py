import os
import datetime
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from src.models.base import Base
from src.models.market import Instrument, Universe, UniverseInstrument, Market

def seed_sovereign_94():
    # Setup Universal (Cloud Ready)
    from src.core.database_manager import SovereignDatabaseManager
    db = SovereignDatabaseManager()
    engine = db.engine
    
    UNIVERSE_NAME = "SOVEREIGN_94"
    
    # 1. SPECIFIC REQUESTS
    # NATU3->NTCO3, BRAV3->RRRP3, YDUQ3/CEAB3 (Already in list below)
    requests = ["NTCO3", "AZUL4", "VAMO3", "RRRP3", "CEAB3", "YDUQ3"]
    
    # 2. BLUE CHIPS (Original 41 + extras)
    blue_chips = [
        'ABEV3', 'B3SA3', 'BBAS3', 'BBDC3', 'BBDC4', 'BBSE3', 'BPAC11', 'BRAP4', 
        'BRFS3', 'BRKM5', 'CCRO3', 'CMIG4', 'CPFE3', 'CPLE6', 'CSAN3', 
        'CSNA3', 'CYRE3', 'EGIE3', 'ELET3', 'ELET6', 'EMBR3', 'ENGI11', 'EQTL3', 
        'EZTC3', 'FLRY3', 'GGBR4', 'GOAU4', 'HAPV3', 'HYPE3', 'IGTI11', 'IRBR3', 
        'JBSS3', 'KLBN11', 'LREN3', 'MGLU3', 'PETR4', 'RENT3', 'VALE3', 'WEGE3',
        'PETR3', 'ITUB4', 'RADL3', 'TOTS3', 'VIVT3', 'SANB11', 'SBSP3', 'SUZB3', 
        'TIMS3', 'USIM5', 'VBBR3', 'RAIL3', 'RDOR3', 'UGPA3', 'PRIO3', 'ASAI3'
    ]
    
    # 3. SMALL CAPS (30 Assets) - User Request
    small_caps = [
        "MILS3", "POMO4", "SIMH3", "LOGG3", "TEND3", "MYPK3", "VLID3", "FRAS3", 
        "KEPL3", "UNIP6", "AESB3", "TAEE11", "ROMI3", "JHSF3", "DIRR3", "CURY3", 
        "EVEN3", "PLPL3", "TRIS3", "AMAR3", "OIBR3", "GOLL4", "MEAL3", "POSI3", 
        "SHUL4", "PTBL3", "TGMA3", "WIZC3", "STBP3", "MDNE3", "MOVI3", "SEQL3"
    ]
    
    full_list = sorted(list(set(requests + blue_chips + small_caps)))
    print(f"📡 Seeding {len(full_list)} assets into {UNIVERSE_NAME}...")

    with Session(engine) as session:
        # Rule 1: Market Authority (BVMF)
        market = session.query(Market).filter_by(code="BVMF").first()
        if not market:
            market = Market(name="B3 - Brasil Bolsa Balcão", code="BVMF", timezone="America/Sao_Paulo")
            session.add(market)
            session.flush()
            print("🏢 Market B3 (BVMF) Created.")

        # Create/Get Universe
        universe = session.query(Universe).filter_by(name=UNIVERSE_NAME).first()
        if not universe:
            universe = Universe(
                name=UNIVERSE_NAME, 
                description="IGTR Sovereign Universe 94 Assets (Blue+Small+Req)"
            )
            session.add(universe)
            session.flush()

        for ticker in full_list:
            instr = session.query(Instrument).filter_by(ticker=ticker).first()
            if not instr:
                instr = Instrument(
                    ticker=ticker, 
                    asset_class="STOCKS", 
                    sector="VARIOUS",
                    market_id=market.id # MANDATORY FK (Rule 1)
                )
                session.add(instr)
                session.flush()
            
            assoc = session.query(UniverseInstrument).filter_by(
                universe_id=universe.id, instrument_id=instr.id
            ).first()
            if not assoc:
                assoc = UniverseInstrument(universe_id=universe.id, instrument_id=instr.id)
                session.add(assoc)
        
        session.commit()
        print(f"✅ Seeding Complete. {UNIVERSE_NAME} Operational.")

if __name__ == "__main__":
    seed_sovereign_94()
