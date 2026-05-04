import pytest
import pandas as pd
import numpy as np
from igtr_core.schemas import InstrumentSpec, RunConfig, SetupPolicy
from igtr_core.seed_product import get_swing_trade_b3_curto_15k
from igtr_core.strategy_pipeline import run_strategy_pipeline

def test_state_machine_exit_tags():
    dates = pd.date_range('2026-01-01', periods=20)
    df = pd.DataFrame({
        'open': np.linspace(10, 30, 20),
        'high': np.linspace(12, 32, 20),
        'low': np.linspace(8, 28, 20),
        'close': np.linspace(11, 31, 20),
        'volume': np.full(20, 1000)
    }, index=dates)
    
    setup = SetupPolicy(allowed_signals=["DONCH"])
    product = get_swing_trade_b3_curto_15k()
    instrument = InstrumentSpec(ticker="TEST3", exchange="B3", asset_class="EQUITIES", point_value=1.0, tick_size=0.01, margin_rate=1.0, slippage_ticks_default=1, commission_fixed=1.0, min_lot=1.0, lot_step=1.0)
    run_config = RunConfig(run_id="test-sm", environment="TEST", user_id="test")
    
    c, tl = run_strategy_pipeline(df, instrument, product, setup, run_config)
    
    # Just asserting it runs and doesn't crash, 
    # capturing the exit_tags if any trades occurred.
    for trade in tl.trades:
        assert trade.exit_tag in ["X_STOP", "X_TP2", "X_EXHAUST"]
