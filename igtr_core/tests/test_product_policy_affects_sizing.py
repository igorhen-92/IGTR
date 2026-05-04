import pytest
from igtr_core.schemas import InstrumentSpec
from igtr_core.seed_product import get_swing_trade_b3_curto_15k
from igtr_core.libs_pro.politica_risco_pro import calculate_position_size

def test_product_policy_affects_sizing():
    product = get_swing_trade_b3_curto_15k()
    instrument = InstrumentSpec(ticker="TEST3", exchange="B3", asset_class="EQUITIES", point_value=1.0, tick_size=0.01, margin_rate=1.0, slippage_ticks_default=1, commission_fixed=1.0, min_lot=1.0, lot_step=1.0)
    
    entry = 10.0
    stop = 9.0
    # risk_dist = 1.0, max_risk = 150 BRL, so max qty = 150 / 1.0 = 150
    
    qty = calculate_position_size(product, instrument, entry, stop, 100.0)
    assert qty == 150.0
    
    # Changing product risk
    product.max_risk_per_trade_brl = 300.0
    qty2 = calculate_position_size(product, instrument, entry, stop, 100.0)
    assert qty2 == 300.0
