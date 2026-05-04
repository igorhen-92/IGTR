from igtr_core.schemas import ProductPolicy, DPlus1Policy

def get_swing_trade_b3_curto_15k() -> ProductPolicy:
    return ProductPolicy(
        product_id="SWING_TRADE_B3_CURTO_15K",
        nome_oficial="Swing Trade B3 Curto 15K",
        mercado="B3",
        asset_class="acoes brasileiras",
        moeda_base="BRL",
        horizonte_operacional="swing curto",
        prazo_alvo_dias_min=2,
        prazo_alvo_dias_max=5,
        initial_capital_brl=15000.00,
        max_capital_brl=30000.00,
        simultaneous_capital_brl=15000.00,
        max_positions=3,
        asset_cap_pct=0.33,
        sector_cap_pct=0.5,
        max_risk_per_trade_brl=150.00, # 1% of 15k
        hard_cap_per_day_brl=450.00,
        acumulo_ganhos=True,
        reinvestimento_ganhos=True,
        overnight_allowed=True,
        allow_short=False,
        allow_leverage=False,
        status_inicial="LAB"
    )

def get_default_d1_policy() -> DPlus1Policy:
    return DPlus1Policy(enabled=True, settlement_days=1)
