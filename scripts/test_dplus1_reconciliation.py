import sys
from datetime import datetime, timedelta
from dotenv import load_dotenv
load_dotenv()
from src.core.database_manager import SovereignDatabaseManager
from src.models.market import Instrument
from src.models.market_data import MarketBar
from src.models.ops import OrderIntent
from src.core.dplus1_review_engine import DPlus1ReviewEngine
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Test_DPlus1")

def run_test():
    db = SovereignDatabaseManager()
    
    # Datas de teste baseadas na aprovacao do plano
    now = datetime.now()
    ontem = now - timedelta(days=1)
    
    d0_str = now.strftime('%Y-%m-%d')
    d1_str = ontem.strftime('%Y-%m-%d')
    
    with db.get_session() as session:
        # 1. Pegar um instrumento real da base
        instr = session.query(Instrument).first()
        if not instr:
            logger.error("Nenhum instrumento na base!")
            sys.exit(1)
            
        ticker = instr.ticker
        logger.info(f"Usando ativo {ticker} para simulacao...")
        
        # 2. Verificar/Criar barra de mercado falsa pra D0
        bar = session.query(MarketBar).filter(
            MarketBar.instrument_id == instr.id,
            MarketBar.timeframe == "1D"
        ).all()
        
        d0_bar = None
        for b in bar:
            if b.time.strftime('%Y-%m-%d') == d0_str:
                d0_bar = b
                break
                
        if not d0_bar:
            logger.info("Inserindo MarketBar (D0) fake para homologacao...")
            d0_bar = MarketBar(
                instrument_id=instr.id,
                time=now,
                timeframe="1D",
                open=30.00,
                high=32.00,
                low=29.50,
                close=31.50,
                volume=0.0,
                source="MOCK_TEST"
            )
            session.add(d0_bar)
            session.commit()
            
        # 3. Inserir OrderIntent em D-1
        logger.info("Inserindo OrderIntent de compra (D-1) fake para homologacao...")
        intent = OrderIntent(
            decision_id="TEST_D1_RECON",
            asset=ticker,
            side="BUY",
            quantity=100,
            price=30.50, # Preço de entrada. Como a Mínima do Mock de D0 é 29.50, ele vai dar HIT.
            stop_price=29.00,
            target_price=33.00,
            execution_mode="SHADOW",
            adapter_receipt="MOCK_REC",
            status="SUBMITTED"
        )
        # Hack the created_at to yesterday
        intent.created_at = ontem
        session.add(intent)
        session.commit()
    
    # 4. Rodar Motor
    engine = DPlus1ReviewEngine()
    engine.run_morning_reconciliation(order_date_str=d1_str, market_date_str=d0_str)

if __name__ == "__main__":
    run_test()
