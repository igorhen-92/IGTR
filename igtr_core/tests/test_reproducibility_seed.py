import pytest
from igtr_core.schemas import VariantPolicy

def test_reproducibility_seed():
    v1 = VariantPolicy(mutation_id="1", variant_id="1", baseline_id="0", random_seed=999, ema_fast_len=10)
    v2 = VariantPolicy(mutation_id="1", variant_id="1", baseline_id="0", random_seed=999, ema_fast_len=10)
    
    assert v1.policy_hash == v2.policy_hash
