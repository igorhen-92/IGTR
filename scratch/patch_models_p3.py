import os

with open('src/models/wave1.py', 'r') as f:
    content = f.read()

# Add SetupTrade
setup_trade_str = """
class SetupTrade(Base, Wave1Mixin):
    __tablename__ = "setup_trades"
    __table_args__ = {"schema": "igtr", "extend_existing": True}

    trade_id: Mapped[str] = mapped_column(String(36), primary_key=True, default=generate_uuid)
    product_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_products.product_id"), index=True)
    setup_type_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_types.type_id"), index=True)
    instance_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_instances.instance_id"), index=True)
    version_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_versions.version_id"), index=True)
    backtest_run_id: Mapped[str] = mapped_column(ForeignKey("igtr.setup_backtest_runs.run_id"), index=True)
    
    instrument_id: Mapped[int] = mapped_column(Integer, index=True)
    symbol: Mapped[str] = mapped_column(String(20), index=True)
    timeframe: Mapped[str] = mapped_column(String(10))
    
    signal_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    entry_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    entry_price: Mapped[float] = mapped_column(Float)
    
    exit_timestamp: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    exit_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    stop_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    target_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    exit_reason: Mapped[Optional[str]] = mapped_column(String(50), nullable=True) # STOP, TARGET, SIGNAL, TIME
    
    position_size: Mapped[float] = mapped_column(Float)
    capital_used: Mapped[float] = mapped_column(Float)
    
    gross_pnl: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    net_pnl: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    pnl_r: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    mfe: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    mae: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    holding_period: Mapped[Optional[int]] = mapped_column(Integer, nullable=True) # em candles
    
    slippage_assumed: Mapped[float] = mapped_column(Float, default=0.0)
    spread_assumed: Mapped[float] = mapped_column(Float, default=0.0)
    fees: Mapped[float] = mapped_column(Float, default=0.0)
    
    liquidity_filter_passed: Mapped[bool] = mapped_column(Boolean, default=True)
    regime_snapshot_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)
    
    data_window_start: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    data_window_end: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    source_data_hash: Mapped[str] = mapped_column(String(128))
    reproducibility_hash: Mapped[str] = mapped_column(String(128))
"""

if "class SetupTrade" not in content:
    content += setup_trade_str

with open('src/models/wave1.py', 'w') as f:
    f.write(content)
print("wave1.py patched for P3!")
