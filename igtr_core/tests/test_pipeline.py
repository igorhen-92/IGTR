import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pydantic import ValidationError

from igtr_core.schemas import InstrumentSpec, InstrumentClass, ProductPolicy, SetupPolicy, RunConfig
from igtr_core.strategy_pipeline import run_strategy_pipeline

@pytest.fixture
def sample_ohlcv():
    dates = pd.date_range(start="2024-01-01", periods=100, freq='D')
    np.random.seed(42)
    close = pd.Series(100 * (1 + np.random.normal(0, 0.01, 100).cumsum()), index=dates)
    high = close * 1.01
    low = close * 0.99
    open_p = close.shift(1).fillna(100)
    vol = np.random.randint(1000, 5000, 100)
    
    df = pd.DataFrame({'open': open_p, 'high': high, 'low': low, 'close': close, 'volume': vol}, index=dates)
    
    # Force an IBREAK setup
    df.loc[df.index[50], 'high'] = df.loc[df.index[49], 'high'] - 0.1
    df.loc[df.index[50], 'low'] = df.loc[df.index[49], 'low'] + 0.1
    df.loc[df.index[50], 'close'] = df.loc[df.index[50], 'open'] + 0.5 # Bullish close
    
    return df

@pytest.fixture
def specs():
    instr = InstrumentSpec(
        ticker="WIN", exchange="B3", asset_class=InstrumentClass.FUTURES,
        tick_size=5.0, point_value=0.2, min_lot=1.0, lot_step=1.0
    )
    prod = ProductPolicy(
        product_id="TEST_PROD", nome_oficial="Test Product", status_inicial="LAB", 
        initial_capital_brl=15000, max_capital_brl=15000,
        simultaneous_capital_brl=15000, max_positions=1, asset_cap_pct=1.0, sector_cap_pct=1.0,
        max_risk_per_trade_brl=250.0, hard_cap_per_day_brl=500.0
    )
    setup = SetupPolicy(
        allowed_signals=["IBREAK", "EENGULF", "DONCH"],
        score_min=0.0 # Force allow
    )
    run_conf = RunConfig(run_id="test_run")
    
    return instr, prod, setup, run_conf

def test_pipeline(sample_ohlcv, specs):
    instr, prod, setup, run_conf = specs
    
    enriched_df, trade_list = run_strategy_pipeline(sample_ohlcv, instr, prod, setup, run_conf)
    
    # Validate TradeList generated
    assert len(trade_list.trades) > 0, "Pipeline should generate at least one trade"
    
    t0 = trade_list.trades[0]
    assert t0.instrument_id == "WIN"
    assert t0.mfe_r >= 0
    assert t0.mae_r >= 0
    assert t0.exit_tag is not None
    assert t0.regime_entry is not None

def test_no_lookahead(sample_ohlcv, specs):
    instr, prod, setup, run_conf = specs
    
    # We alter the future (t+5) and check if the signal at t changes
    df1 = sample_ohlcv.copy()
    df2 = sample_ohlcv.copy()
    
    df2.loc[df2.index[60], 'close'] = 9999.0
    
    res1, _ = run_strategy_pipeline(df1, instr, prod, setup, run_conf)
    res2, _ = run_strategy_pipeline(df2, instr, prod, setup, run_conf)
    
    # The signal side at index 51 (the day after inside bar) must be identical
    assert res1.iloc[51]['exec_signal_side'] == res2.iloc[51]['exec_signal_side'], "Look-ahead bias detected in signals!"
    assert res1.iloc[51]['exec_quality_score'] == res2.iloc[51]['exec_quality_score'], "Look-ahead bias detected in quality score!"

def test_setuppolicy_bounds():
    # Should pass
    SetupPolicy(tp1_r=2.0)
    
    # Should fail boundary validation
    with pytest.raises(ValidationError):
        SetupPolicy(tp1_r=0.1) # Less than 0.2
        
    with pytest.raises(ValidationError):
        SetupPolicy(giveback_pct=105.0) # Greater than 90.0

def test_risk_policy_no_brl_in_setup():
    setup = SetupPolicy()
    
    # Ensure no BRL fields in SetupPolicy
    setup_fields = setup.model_dump().keys()
    for field in setup_fields:
        assert "brl" not in field.lower(), f"Found BRL in SetupPolicy: {field}"

def test_trade_list_schema(specs):
    instr, prod, setup, run_conf = specs
    from igtr_core.schemas import TradeRecord
    import uuid
    
    # Valid Trade Record
    tr = TradeRecord(
        trade_id=str(uuid.uuid4()),
        setup_policy_hash="test",
        product_id="test",
        instrument_id="test",
        ticker="test",
        side=1,
        entry_time=datetime.now(),
        entry_price=100.0,
        entry_signal="test",
        entry_tag="test",
        regime_entry="TREND",
        context_score_entry=100,
        quality_score_entry=100,
        risk_size=1,
        stop_initial=90.0,
        run_id="test"
    )
    assert tr.exit_tag is None
