from igtr_core.schemas import ProductPolicy, InstrumentSpec

def calculate_position_size(product: ProductPolicy, instr: InstrumentSpec, entry_price: float, stop_price: float, quality_score: float) -> float:
    """
    Sizing decoupled from the setup.
    BRL logic lives only here.
    """
    risk_per_unit = abs(entry_price - stop_price)
    if risk_per_unit <= 0:
        return 0.0
    
    # Kelly fraction heuristic: size scales linearly with quality > 60
    confidence_multiplier = max(0.1, (quality_score - 50) / 50.0)
    
    target_risk = product.max_risk_per_trade_brl * confidence_multiplier
    
    raw_qty = target_risk / (risk_per_unit * instr.point_value)
    
    # Floor to lot step
    qty = (raw_qty // instr.lot_step) * instr.lot_step
    
    if qty < instr.min_lot:
        return 0.0
        
    # Cap by max position value
    notional = qty * entry_price * instr.point_value
    if notional > (product.max_capital_brl * product.asset_cap_pct):
        max_qty_by_cap = (product.max_capital_brl * product.asset_cap_pct) / (entry_price * instr.point_value)
        qty = (max_qty_by_cap // instr.lot_step) * instr.lot_step
        
    return qty
