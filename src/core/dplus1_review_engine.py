import logging
from datetime import datetime
from sqlalchemy import cast, Date
from sqlalchemy.orm import Session

from src.core.database_manager import SovereignDatabaseManager
from src.core.webhook_manager import WebhookManager
from src.models.market import Instrument
from src.models.market_data import MarketBar
from src.models.ops import OrderIntent

logger = logging.getLogger("DPlus1ReviewEngine")
logger.setLevel(logging.INFO)

class DPlus1ReviewEngine:
    """
    Seção 18 do Blueprint: Reconciliação Cognitiva D+1.
    Audita OrderIntents passadas frente aos MarketBars atuais,
    calculando se as entradas foram acionadas e identificando MAE/MFE.
    """
    
    def __init__(self):
        self.db = SovereignDatabaseManager()

    def run_morning_reconciliation(self, order_date_str: str, market_date_str: str):
        """
        Executa auditoria manual (ou cronometrada) das intencoes feitas em `order_date_str`
        com base no open/high/low/close do `market_date_str`.
        As strings de data devem estar no formato YYYY-MM-DD.
        """
        logger.info(f"[D+1] Iniciando Reconciliação: Ordens de {order_date_str} no Pregão {market_date_str}")
        
        # O SQLAlchemy nao exportou DPlus1Review diretamente pelo ORM module nas models, entao vamos puxar do schema dinamico
        from src.core.database_manager import DPlus1Review

        with self.db.get_session() as session:
            # Puxamos intents que ainda estão pendentes de reconciliação (status='SUBMITTED')
            # Na comparacao de strings, vamos garantir compatibilidade com datetime.
            intents = session.query(OrderIntent).filter(
                OrderIntent.status == "SUBMITTED"
            ).all()
            
            # Filtra na mo caso haja problemas de timezone no banco
            target_intents = [
                idx for idx in intents 
                if idx.created_at and idx.created_at.strftime('%Y-%m-%d') == order_date_str
            ]
            
            logger.info(f"[D+1] {len(target_intents)} OrderIntents pendentes encotrados para a data D-1 ({order_date_str}).")
            
            for intent in target_intents:
                # Localizar Instrumento (Ticker Base)
                instrument = session.query(Instrument).filter(Instrument.ticker == intent.asset).first()
                if not instrument:
                    logger.warning(f"Ativo {intent.asset} não encontrado na base de instrumentos. Skip.")
                    continue
                
                # Coletar a MarketBar "D0" respectiva (timeframe="1D" e time combinando o dia).
                # Buscamos a barra do dia exato.
                bar = session.query(MarketBar).filter(
                    MarketBar.instrument_id == instrument.id,
                    MarketBar.timeframe == "1D"
                ).all()
                
                d0_bar = None
                for b in bar:
                    if b.time.strftime('%Y-%m-%d') == market_date_str:
                        d0_bar = b
                        break
                        
                if not d0_bar:
                    logger.warning(f"MarketBar diária para {intent.asset} na data {market_date_str} não encontrada. Skip.")
                    continue
                
                # ==============================================================
                # MOTOR DE CONCILIAÇÃO MÁXIMA
                # ==============================================================
                
                exec_status = "FAILED"
                actual_mae = 0.0
                actual_mfe = 0.0
                preco_intent = float(intent.price)
                
                if intent.side == "BUY":
                    # Gap de Fuga (Abriu acima do preco que eu queria pagar) e mínima não voltou pra buscar?
                    if d0_bar.low > preco_intent:
                        exec_status = "MISSED_BY_GAP"
                    else:
                        exec_status = "HIT"
                        # Comprei! Excursão a meu favor (MFE) é a Máxima menos o preço.
                        actual_mfe = float(d0_bar.high) - preco_intent
                        # Excursão contra mim (MAE) é o preço menos a Mínima.
                        actual_mae = preco_intent - float(d0_bar.low)
                
                elif intent.side == "SELL":
                    if d0_bar.high < preco_intent:
                        exec_status = "MISSED_BY_GAP"
                    else:
                        exec_status = "HIT"
                        # Vendi! Excursão a favor é preco alvo - minima
                        actual_mfe = preco_intent - float(d0_bar.low)
                        # Excursão contra é maxima - preco alvo
                        actual_mae = float(d0_bar.high) - preco_intent
                
                # Construir e salvar o Evidence Pack usando a tabela formal do Blueprint 3.0
                from src.models.ops import ExecutionRealityVsSignal
                
                # Assume-se que a corretora tentou pegar a abertura (open) se bateu de cara no gap. 
                # Um slippage basico = (open - intent) em BPS
                slippage_bps = 0.0
                real_entry = float(d0_bar.open) if exec_status == "HIT" else None
                
                if real_entry and preco_intent > 0:
                    slippage_bps = abs((real_entry - preco_intent) / preco_intent) * 10000

                review = ExecutionRealityVsSignal(
                    decision_id=intent.decision_id or f"MANUAL_{intent.id}",
                    setup_id="UNKNOWN",
                    target_asset=intent.asset,
                    signal_entry_price=preco_intent,
                    real_entry_price=real_entry,
                    slippage_bps=slippage_bps,
                    execution_gap_reason=exec_status if exec_status == "MISSED_BY_GAP" else None,
                    is_missed=(exec_status == "MISSED_BY_GAP"),
                    max_favorable_excursion=actual_mfe,
                    max_adverse_excursion=actual_mae
                )
                session.add(review)
                
                # Consolidar o Tracking
                intent.status = "RECONCILED"
                session.commit()
                
                logger.info(f"[D+1] Processado {intent.asset} -> Status: {exec_status} | MAE: {actual_mae:.2f} | MFE: {actual_mfe:.2f}")
                
                # Notificar Delivery/Telegram
                briefing_msg = f"Auditoria D+1: A indicação de {intent.asset} de ontem ({intent.side} @ {preco_intent}) resultou em {exec_status}. MFE: {actual_mfe:.2f} | MAE: {actual_mae:.2f}"
                WebhookManager.send_dplus1_briefing(briefing_msg)
                
            logger.info("[D+1] Reconciliação Matinal Concluída.")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    logger.warning("Uso direto via __main__ engatilha datas fixas apenas para teste manual.")
