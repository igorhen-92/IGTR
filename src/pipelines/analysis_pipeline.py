from typing import Any, Dict, List
from sqlalchemy.orm import Session
from src.pipelines.base import BasePipeline
from src.repositories.market_repo import InstrumentRepository
from src.repositories.market_data_repo import MarketDataRepository
from src.services.analysis.signal_engine import SignalEngine
from src.services.analysis.scoring_engine import ScoringEngine
from src.services.analysis.advisory_engine import AdvisoryEngine
from src.models.ops import SignalResult, ScoreResult, AdvisoryResult, TaskRun
from src.utils.logger import base_logger as logger

class AnalysisPipeline(BasePipeline):
    """
    Orchestrates the analysis of market data to generate signals and scores.
    Flow: Read Data -> SignalEngine -> ScoringEngine -> Persist.
    """
    def __init__(
        self, 
        md_repo: MarketDataRepository, 
        instr_repo: InstrumentRepository,
        scoring_engine: ScoringEngine
    ):
        super().__init__(name="Analysis")
        self.md_repo = md_repo
        self.instr_repo = instr_repo
        self.scoring_engine = scoring_engine
        self.signal_engine = SignalEngine()
        self.advisory_engine = AdvisoryEngine()

    def _execute(self, session: Session, pipeline_run_id: int, **kwargs) -> Dict[str, Any]:
        tickers = kwargs.get("tickers", [])
        timeframe = kwargs.get("timeframe", "1d")
        lookback = kwargs.get("lookback", 100) # Number of bars to analyze

        results = {"processed": 0, "signals_generated": 0, "scores_generated": 0}

        # 1. Resolve Instruments if tickers provided, else get all
        if tickers:
            instruments = [self.instr_repo.get_by_ticker(session, t) for t in tickers]
            instruments = [i for i in instruments if i]
        else:
            instruments = self.instr_repo.get_all(session)

        for instrument in instruments:
            # Task Tracking
            task_run = TaskRun(
                pipeline_run_id=pipeline_run_id,
                task_name=f"Analyze {instrument.ticker}",
                status="running"
            )
            session.add(task_run)
            session.flush()

            try:
                # 2. Fetch data for analysis
                bars = self.md_repo.get_by_instrument_timeframe(
                    session, 
                    instrument_id=instrument.id, 
                    timeframe=timeframe,
                    limit=lookback
                )
                
                # Order by time ascending (repositories usually return newest first)
                bars = sorted(bars, key=lambda x: x.time)

                if len(bars) < 2:
                    logger.warning(f"No sufficient data for analysis of {instrument.ticker}")
                    task_run.status = "fail"
                    task_run.error_message = "No data"
                    continue

                # 3. Generate Signals
                signals = [
                    self.signal_engine.calculate_trend(bars),
                    self.signal_engine.calculate_momentum(bars),
                    self.signal_engine.calculate_breakout(bars)
                ]

                # 4. Save Signals
                for sig in signals:
                    sig_res = SignalResult(
                        instrument_id=instrument.id,
                        pipeline_run_id=pipeline_run_id,
                        correlation_id=kwargs.get("correlation_id", "STUB-CID"),
                        signal_name=sig["name"],
                        value=sig["value"],
                        condition_met=sig["met"],
                        explanation=sig["explanation"]
                    )
                    session.add(sig_res)
                    results["signals_generated"] += 1

                # 5. Generate and Save Score
                score_data = self.scoring_engine.calculate_score(signals)
                score_res = ScoreResult(
                    instrument_id=instrument.id,
                    pipeline_run_id=pipeline_run_id,
                    correlation_id=kwargs.get("correlation_id", "STUB-CID"),
                    total_score=score_data["total_score"],
                    breakdown_json=score_data["breakdown"],
                    status=score_data["status"]
                )
                session.add(score_res)
                results["scores_generated"] += 1

                # 6. Generate and Save Advisory (Conselho)
                advice_data = self.advisory_engine.generate_advice(score_data)
                advisory_res = AdvisoryResult(
                    instrument_id=instrument.id,
                    pipeline_run_id=pipeline_run_id,
                    correlation_id=kwargs.get("correlation_id", "STUB-CID"),
                    advice_text=advice_data["advice"],
                    is_consistent=advice_data["is_consistent"],
                    observations=advice_data["observations"]
                )
                session.add(advisory_res)
                
                task_run.status = "success"
                results["processed"] += 1

            except Exception as e:
                logger.error(f"Error in analysis of {instrument.ticker}: {e}")
                task_run.status = "fail"
                task_run.error_message = str(e)[:1000]
                session.rollback()

        return results
