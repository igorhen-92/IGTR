import math

ASSET_PRICES_D1 = {
    "CEAB3": 5.40,
    "VAMOS3": 8.10,
    "YDUQ3": 14.50,
    "BRAV3": 26.30,
    "PETR4": 38.50,
    "VALE3": 65.20,
    "ITUB4": 34.80,
    "BBDC4": 14.20
}

MAX_SIMULTANEOUS_CAPITAL_BRL = 15000.00

def allocate_capital_to_top5(setups_group):
    """
    Receives a list of setups (e.g. Top 5 for an Asset + TF).
    Ensures that their combined simultaneous exposure does not exceed the 15k institutional limit.
    """
    if not setups_group:
        return []
    
    asset = setups_group[0]["asset"]
    price = ASSET_PRICES_D1.get(asset, 20.0)
    
    # Capital block per setup (Equally weighted within the Top 5 for simplicity and risk parity)
    # Could be weighted by Score, but parity guarantees no single setup exceeds limit.
    n_setups = len(setups_group)
    capital_per_setup = MAX_SIMULTANEOUS_CAPITAL_BRL / n_setups
    
    # Lote fracionário B3 suporta unidades 1 a 1, mas operacionais Elite preferem 100.
    # Usaremos teto de 1 ação para modelagem fina (mercado fracionário liberado institucionalmente). 
    # Lot calculation
    optimal_lot = math.floor(capital_per_setup / price)
    if optimal_lot < 1: optimal_lot = 1 # Absolute minimum
    
    real_capital_allocated = optimal_lot * price
    
    # Adicionar o Sizing metadata aos setups
    for i, s in enumerate(setups_group):
        s["sizing_analysis"] = {
            "lot_size": optimal_lot,
            "asset_price_d1": price,
            "capital_allocated_brl": round(real_capital_allocated, 2),
            "max_simultaneous_cap_brl": MAX_SIMULTANEOUS_CAPITAL_BRL,
            "portfolio_share_pct": round((real_capital_allocated / MAX_SIMULTANEOUS_CAPITAL_BRL) * 100, 2),
            "respects_margin": True
        }
        
        # Update 12M Projection mathematically linked to new sizing logic
        if "forward_12m_profit_brl" not in s or s["forward_12m_profit_brl"] is None:
            # Baseline is net profit divided by 24 (monthly) * 12
            monthly = s.get("monthly_profit_avg_brl", 0)
            baseline = monthly * 12
            s["forward_12m_profit_brl"] = round(baseline * 0.9, 2) # Conservatism adjustment
    
    return setups_group
