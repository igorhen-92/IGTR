import pytest
import pandas as pd
import numpy as np
from igtr_core.schemas import SetupPolicy
from igtr_core.libs_pro.sinais_pro import generate_signals

def test_each_signal_no_lookahead():
    # Setup dataframe with 100 rows
    dates = pd.date_range('2026-01-01', periods=100)
    df = pd.DataFrame({
        'open': np.random.uniform(10, 20, 100),
        'high': np.random.uniform(20, 30, 100),
        'low': np.random.uniform(5, 10, 100),
        'close': np.random.uniform(10, 20, 100),
        'volume': np.random.uniform(1000, 5000, 100)
    }, index=dates)
    
    setup = SetupPolicy(
        allowed_signals=[
            "IBREAK", "EENGULF", "IDOUBLE", "DONCH", "ORBRK", "ORFAD", "RETEST",
            "VTRACK", "BOPB", "BOSCONT", "LWBARS", "NR7", "EMAPB", "EMAX",
            "RSIPB", "BBSQ", "TLBRK", "TURTLESOUP", "3BP"
        ]
    )
    
    # Run once
    res1 = generate_signals(df, setup)
    
    # Run twice with future manipulation
    df2 = df.copy()
    df2.iloc[55, df2.columns.get_loc('close')] = 9999.0
    res2 = generate_signals(df2, setup)
    
    # Ensure signal execution at t=55 is identical (because it uses t=54 data)
    assert res1.iloc[55]['exec_signal_side'] == res2.iloc[55]['exec_signal_side']
    
    # Ensure signal generated at t=54 is identical
    assert res1.iloc[54]['signal_side'] == res2.iloc[54]['signal_side']
