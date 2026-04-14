from typing import List
from sqlalchemy.orm import Session
from src.models.ops import PortfolioDecision, PortfolioPosition, PositionLifecycleEvent
from src.models.market import Instrument
from src.config.thresholds import RiskConfig
from src.utils.logger import base_logger as logger
from src.utils.execution_context import set_execution_context
from src.services.governance.governance_engine import GovernanceEngine

class PositionEngine:
    """
    T9 Execution Engine.
    Converts logical PortfolioDecisions into actionable PortfolioPositions sizing Capital and Risk.
    Guarantees 1:1 persistence.
    """

    @staticmethod
    def apply_positions(session: Session, pipeline_run_id: int) -> int:
        """
        Reads PortfolioDecisions for the given pipeline run.
        Generates physical allocations or flags as SKIPPED/BLOCKED.
        Enforces global exposure limits.
        """
        decisions = session.query(PortfolioDecision, Instrument).join(
            Instrument, PortfolioDecision.instrument_id == Instrument.id
        ).filter(
            PortfolioDecision.pipeline_run_id == pipeline_run_id
        ).order_by(PortfolioDecision.rank).all()
        
        if not decisions:
            return 0
            
        positions_created = 0
        
        # Current exposure
        current_open_poses = session.query(PortfolioPosition).filter(PortfolioPosition.status == "OPEN").all()
        current_exposure = sum(float(p.capital_allocated) for p in current_open_poses)
        current_count = len(current_open_poses)
        
        for dec, inst in decisions:
            # Set context for logging
            set_execution_context(pipeline_run_id=pipeline_run_id, decision_run_id=dec.id)
            
            # 1. Native Governance Enforcement
            gov_dec = GovernanceEngine.enforce_policies(session, dec, inst.ticker)
            if gov_dec:
                logger.info(f"GOVERNANCE | Policy enforced on {dec.id} | Action: {dec.action}")
            
            status = "OPEN"
            capital_allocated = 0.0
            position_size = 0.0
            entry_price = 100.00 # Mock price
            action = dec.action
            
            # Initial Block check
            if action == "IGNORAR" or action == "AGUARDAR" or not dec.advisory_override and action != "COMPRAR":
                status = "SKIPPED"
                if action == "IGNORAR":
                    status = "BLOCKED"
            
            # Sizing mechanics for BUYS
            if status == "OPEN":
                if dec.conviction_level == "ALTA":
                    multiplier = RiskConfig.ALLOCATION_ALTA
                elif dec.conviction_level == "MEDIA":
                    multiplier = RiskConfig.ALLOCATION_MEDIA
                else:
                    multiplier = RiskConfig.ALLOCATION_BAIXA
                    
                capital_pot = RiskConfig.BASE_CAPITAL * RiskConfig.RISK_PER_TRADE_PERCENT * multiplier * 10 
                
                # Check Global Exposure Limits
                if current_count >= RiskConfig.MAX_SIMULTANEOUS_POSITIONS:
                    status = "BLOCKED"
                    action = "LIM_COUNT"
                    logger.warning(
                        f"Risk Block: {inst.ticker} | Rule: MAX_SIMULTANEOUS_POSITIONS | "
                        f"Count: {current_count} | RUN: {pipeline_run_id} | DEC: {dec.id}"
                    )
                elif current_exposure + capital_pot > RiskConfig.MAX_TOTAL_EXPOSURE:
                    status = "BLOCKED"
                    action = "LIM_EXPOSURE"
                    logger.warning(
                        f"Risk Block: {inst.ticker} | Rule: MAX_TOTAL_EXPOSURE | "
                        f"Current: {current_exposure:.2f} | Projected: {current_exposure + capital_pot:.2f} | "
                        f"Limit: {RiskConfig.MAX_TOTAL_EXPOSURE:.2f} | "
                        f"RUN: {pipeline_run_id} | DEC: {dec.id}"
                    )
                else:
                    capital_allocated = capital_pot
                    position_size = capital_pot / entry_price
                    current_count += 1
                    current_exposure += capital_pot
            
            pos = PortfolioPosition(
                pipeline_run_id=pipeline_run_id,
                instrument_id=inst.id,
                decision_id=dec.id,
                ticker=inst.ticker,
                action=action if status == "OPEN" else dec.action,
                position_size=position_size,
                capital_allocated=capital_allocated,
                entry_price=entry_price,
                status=status
            )
            session.add(pos)
            session.flush()

            # Record Lifecycle Event if OPEN
            if status == "OPEN":
                event = PositionLifecycleEvent(
                    position_id=pos.id,
                    old_status="NEW",
                    new_status="OPEN",
                    reason="STRATEGY_ENTRY"
                )
                session.add(event)
                logger.info(
                    f"Risk Allocated: {inst.ticker} | Size: {position_size:.4f} | Conviction: {multiplier}x | "
                    f"RUN: {pipeline_run_id} | DEC: {dec.id}"
                )
            
        session.flush()
        return positions_created
