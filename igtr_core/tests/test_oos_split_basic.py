import pytest

def test_oos_split_basic():
    # Placeholder for the data split mechanic
    # In Phase 3 this will actually take a dataframe and split it.
    in_sample_pct = 0.7
    total_data = 1000
    is_data = int(total_data * in_sample_pct)
    oos_data = total_data - is_data
    
    assert is_data == 700
    assert oos_data == 300
