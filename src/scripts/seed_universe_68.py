import os
from dotenv import load_dotenv
load_dotenv()

from src.core.database_manager import SovereignDatabaseManager
from src.models.market import Market, Instrument, Universe, UniverseInstrument

TICKERS_68 = [
    "PETR4", "VALE3", "ITUB4", "BBDC4", "BBAS3", "B3SA3", "ABEV3", "WEGE3", "ELET3", "ELET6",
    "RENT3", "ITSA4", "RADL3", "SUZB3", "EQUA3", "BPAC11", "JBSS3", "BBSE3", "VIVT3", "HAPV3",
    "LREN3", "ENEV3", "SBSP3", "CMIG4", "CSAN3", "TOTS3", "KLBN11", "CPLE6", "TIMS3", "EGIE3",
    "UGPA3", "VBBR3", "CCRO3", "CPFE3", "NTCO3", "CSNA3", "GGBR4", "BRFS3", "ENGI11", "YDUQ3",
    "CRFB3", "MULT3", "VAMO3", "TAEE11", "MGLU3", "FLRY3", "ALOS3", "CYRE3", "BRKM5", "GOAU4",
    "CVCB3", "MRFG3", "AZUL4", "USIM5", "PRIO3", "RRRP3", "RAIZ4", "SMTO3", "PCAR3", "ARZZ3",
    "SLCE3", "SOMA3", "RDOR3", "CMIN3", "ASAI3", "RECV3", "VIVA3", "PETR3"
]

def seed_universe():
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        b3_market = session.query(Market).filter_by(code="BVMF").first()
        if not b3_market:
            b3_market = Market(name="B3 S.A.", code="BVMF", timezone="America/Sao_Paulo")
            session.add(b3_market)
            session.flush()

        universe = session.query(Universe).filter_by(name="IGTR_B3_SWING_CURTO_1H").first()
        if not universe:
            universe = Universe(name="IGTR_B3_SWING_CURTO_1H", description="Universo 68 Ativos B3")
            session.add(universe)
            session.flush()

        instruments_added = 0
        for ticker in TICKERS_68:
            instrument = session.query(Instrument).filter_by(ticker=ticker).first()
            if not instrument:
                instrument = Instrument(ticker=ticker, asset_class="STOCKS", market_id=b3_market.id)
                session.add(instrument)
                session.flush()
                instruments_added += 1

            bind = session.query(UniverseInstrument).filter_by(universe_id=universe.id, instrument_id=instrument.id).first()
            if not bind:
                bind = UniverseInstrument(universe_id=universe.id, instrument_id=instrument.id)
                session.add(bind)

        session.commit()
        print(f"[+] Universo 68 inicializado com sucesso. Novos instrumentos inseridos: {instruments_added}")

if __name__ == "__main__":
    seed_universe()
