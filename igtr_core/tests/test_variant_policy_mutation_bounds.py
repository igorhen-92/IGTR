import pytest
from pydantic import ValidationError
from igtr_core.schemas import VariantPolicy

def test_variant_policy_mutation_bounds():
    # Should work
    vp = VariantPolicy(
        mutation_id="mut-1", variant_id="var-1", baseline_id="base-1", random_seed=42,
        tp1_r=2.0
    )
    assert vp.tp1_r == 2.0
    
    # Should fail due to bounds
    with pytest.raises(ValidationError):
        VariantPolicy(
            mutation_id="mut-1", variant_id="var-1", baseline_id="base-1", random_seed=42,
            tp1_r=15.0 # Max is 8.0
        )
