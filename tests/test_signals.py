import pytest
import pandas as pd
import numpy as np
from src.services.universal.entrada_pro_v2 import EntradaProV2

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

def test_indicators_initialization():
    df = create_mock_df()
    ep = EntradaProV2(df)
    assert 'ema_9' in ep.df.columns
    assert 'rsi_14' in ep.df.columns
    assert 'donch_high_20' in ep.df.columns

def test_ibreak_signal():
    df = create_mock_df(10)
    # Force an Inside Bar at index 2 (prev=2, pre2=1)
    df.loc[df.index[1], ['high', 'low']] = [105, 95]
    df.loc[df.index[2], ['high', 'low']] = [102, 98]
    # Breakout at index 3
    df.loc[df.index[3], ['high', 'low', 'open', 'close']] = [106, 100, 101, 104]
    
    ep = EntradaProV2(df)
    sig = ep.cand_ibreak(3)
    assert sig is not None
    assert sig['metodo'] == "IBREAK"
    assert sig['direction'] == 1

def test_eengulf_signal():
    df = create_mock_df(10)
    # Prev Bear (index 1)
    df.loc[df.index[1], ['open', 'close', 'high', 'low']] = [102, 98, 103, 97]
    # Curr Bull Engulf (index 2)
    df.loc[df.index[2], ['open', 'close', 'high', 'low']] = [97, 103, 104, 96]
    
    ep = EntradaProV2(df)
    sig = ep.cand_eengulf(2)
    assert sig is not None
    assert sig['metodo'] == "EENGULF"
    assert sig['direction'] == 1

def test_detect_all_smoke():
    df = create_mock_df(50)
    ep = EntradaProV2(df)
    for i in range(20, 50):
        sigs = ep.detect_all(i)
        assert isinstance(sigs, list)
