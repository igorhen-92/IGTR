import pytest
import pandas as pd
import numpy as np
from src.core.vcore.sinais_pro import SinaisPro, SignalFamily

def create_mock_df(size=100):
    """Creates a basic mock dataframe for testing."""
    dates = pd.date_range(start="2024-01-01", periods=size, freq="h")
    df = pd.DataFrame({
        "open": np.linspace(10, 11, size),
        "high": np.linspace(10.5, 11.5, size),
        "low": np.linspace(9.5, 10.5, size),
        "close": np.linspace(10.1, 11.1, size),
        "volume": np.ones(size) * 1000
    }, index=dates)
    return df

def test_sinais_pro_initialization():
    sp = SinaisPro()
    assert sp.doctrine is None

def test_ibreak_signal_vectorized():
    df = create_mock_df(100)
    # Prev candle index = -2. Its previous is -3.
    # Make index -2 an inside bar of -3
    h3 = df.iloc[-3]['high']
    l3 = df.iloc[-3]['low']
    df.loc[df.index[-2], ['high', 'low']] = [h3 - 0.1, l3 + 0.1]
    
    # Breakout at index -1
    h2 = df.iloc[-2]['high']
    l2 = df.iloc[-2]['low']
    df.loc[df.index[-1], ['high', 'low', 'open', 'close']] = [h2 + 0.5, l2, 10.0, 11.0]
    
    sp = SinaisPro()
    opps = sp.scan_opportunities_vectorized(df)
    ibreak_opps = [o for o in opps if o.method_name == "IBREAK"]
    
    assert len(ibreak_opps) > 0
    assert ibreak_opps[0].family == SignalFamily.BREAKOUT

def test_eengulf_signal_vectorized():
    df = create_mock_df(100)
    # Prev Bear (index -2)
    df.loc[df.index[-2], ['open', 'close', 'high', 'low']] = [10.2, 9.8, 10.3, 9.7]
    # Curr Bull Engulf (index -1)
    df.loc[df.index[-1], ['open', 'close', 'high', 'low']] = [9.7, 10.3, 10.4, 9.6]
    
    sp = SinaisPro()
    opps = sp.scan_opportunities_vectorized(df)
    
    engulf_opps = [o for o in opps if o.method_name == "EENGULF"]
    assert len(engulf_opps) > 0
    assert engulf_opps[0].family == SignalFamily.STRUCTURAL_REVERSAL
    assert engulf_opps[0].price_plan.is_long is True

def test_empty_dataframe():
    df = pd.DataFrame()
    sp = SinaisPro()
    opps = sp.scan_opportunities_vectorized(df)
    assert len(opps) == 0
