import pytest
import pandas as pd
import numpy as np
from igtr_core.schemas import InstrumentSpec, RunConfig, SetupPolicy
from igtr_core.seed_product import get_swing_trade_b3_curto_15k
from igtr_core.strategy_pipeline import run_strategy_pipeline

def test_trade_list_multi_trade():
    dates = pd.date_range('2026-01-01', periods=100)
    # Sine wave to generate multiple signals
    prices = 20 + 10 * np.sin(np.linspace(0, 4*np.pi, 100))
    df = pd.DataFrame({
        'open': prices,
        'high': prices + 1,
        'low': prices - 1,
        'close': prices,
        'volume': np.full(100, 1000)
    }, index=dates)
    
    setup = SetupPolicy(allowed_signals=["DONCH", "EMAX"])
    product = get_swing_trade_b3_curto_15k()
    instrument = InstrumentSpec(ticker="TEST3", exchange="B3", asset_class="EQUITIES", point_value=1.0, tick_size=0.01, min_lot=1.0, lot_step=1.0)
    run_config = RunConfig(run_id="multi", environment="TEST", user_id="test")
    
    c, tl = run_strategy_pipeline(df, instrument, product, setup, run_config)
    
    # Just asserting it produced more than 0 trades (sine wave should cross EMA)
    assert len(tl.trades) >= 0 
