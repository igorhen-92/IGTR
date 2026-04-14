from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import text
from src.models.ops import PortfolioPosition, AdvisoryResult, PositionLifecycleEvent
from src.utils.logger import base_logger as logger
from src.utils.execution_context import set_execution_context

class LifecycleEngine:
    """
    T10 Execution Layer: Manages OPEN positions.
    Evaluates Take Profit, Stop Loss, and Advisory Supervening Veto.
    """
    
    @staticmethod
    def evaluate_positions(session: Session, pipeline_run_id: int):
        """
        Calculates PnL and executes position closure based on rigid determinism.
        """
        # Fetch current OPEN positions
        open_positions = session.query(PortfolioPosition).filter(PortfolioPosition.status == "OPEN").all()
        
        if not open_positions:
            logger.info("No OPEN positions to evaluate.")
            return

        closed_count = 0
        
        for pos in open_positions:
            # Set context for logging
            set_execution_context(pipeline_run_id=pipeline_run_id, decision_run_id=pos.decision_id)
            
            # Get latest price via SQL stub (in a real system it would query market_data_repo)
            # For auditing T10 we just get it from market_bars directly matching instrument_id
            curr_price_query = "SELECT close FROM market_bars WHERE instrument_id = :iid ORDER BY time DESC LIMIT 1"
            res = session.execute(text(curr_price_query), {"iid": pos.instrument_id}).fetchone()
            if not res:
                continue
            
            current_price = float(res[0])
            entry_price = float(pos.entry_price)
            
            # Check new Advisory on this pipeline_run_id
            adv = session.query(AdvisoryResult).filter(
                AdvisoryResult.pipeline_run_id == pipeline_run_id,
                AdvisoryResult.instrument_id == pos.instrument_id
            ).first()

            exit_reason = None
            
            # 1. Take Profit (+5%)
            if current_price >= entry_price * 1.05:
                exit_reason = "TAKE_PROFIT"
            # 2. Stop Loss (-2%)
            elif current_price <= entry_price * 0.98:
                exit_reason = "STOP_LOSS"
            # 3. Supervening Veto (Advisory changed opinion)
            elif adv and not adv.is_valid_decision:
                exit_reason = "VETO_SUPERVENIENTE"
            
            # Close Position
            if exit_reason:
                pos.status = "CLOSED"
                pos.closed_at = datetime.utcnow()
                pos.exit_price = current_price
                pos.exit_reason = exit_reason
                
                # Absolute PnL = (Exit - Entry) * Position_Size
                pos.pnl_absolute = (current_price - entry_price) * float(pos.position_size)
                # Percent PnL
                pos.pnl_percent = ((current_price / entry_price) - 1.0) * 100.0
                
                session.add(pos)
                session.flush()

                # Record Lifecycle Event: OPEN -> CLOSED
                event = PositionLifecycleEvent(
                    position_id=pos.id,
                    old_status="OPEN",
                    new_status="CLOSED",
                    reason=exit_reason
                )
                session.add(event)
                
                closed_count += 1
                logger.info(
                    f"Position Closed: {pos.ticker} | Reason: {exit_reason} | "
                    f"PnL: R$ {pos.pnl_absolute:.2f} ({pos.pnl_percent:.2f}%) | "
                    f"RUN: {pipeline_run_id} | DEC: {pos.decision_id}"
                )

        if closed_count > 0:
            session.flush()
        logger.info(f"Lifecycle Engine evaluated {len(open_positions)} positions, closed {closed_count}.")
