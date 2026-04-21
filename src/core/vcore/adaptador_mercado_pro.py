from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import time

@dataclass
class SessionModel:
    market_open: time
    market_close: time
    auction_start: Optional[time] = None
    auction_end: Optional[time] = None
    timezone: str = "America/Sao_Paulo"

@dataclass
class CalendarModel:
    trading_days: List[int] = field(default_factory=lambda: [0, 1, 2, 3, 4]) # Mon-Fri
    exchange_holidays: List[str] = field(default_factory=list)

@dataclass
class CostModel:
    brokerage_fee_fixed: float = 0.0
    brokerage_fee_pct: float = 0.0
    exchange_fee_pct: float = 0.000300  # B3 emolumentos base
    iss_pct: float = 0.0965

@dataclass
class LotModel:
    standard_lot: int = 100
    min_lot: int = 100
    lot_step: int = 100
    odd_lot_allowed: bool = True

@dataclass
class TickModel:
    tick_size: float = 0.01
    tick_value: float = 0.01

@dataclass
class ProxyPack:
    primary_ticker: str
    correlation_expected: float
    weight: float

@dataclass
class MarketConstraintPack:
    max_slippage_bps: float = 15.0
    overnight_margin_multiplier: float = 1.0
    daytrade_margin_multiplier: float = 0.2

@dataclass
class MarketBehaviorPack:
    structural_volatility_score: float = 0.0
    gap_frequency_score: float = 0.0

@dataclass
class ExecutionEnvironmentClass:
    execution_venue: str
    routing_type: str
    simulated_delay_ms: int = 0

class AdaptadorMercadoPro:
    """
    Biblioteca 1: Adaptador de Mercado.
    Define as leis físicas inflexíveis do ativo (horários, custos estruturais, lote, tick).
    Nenhuma biblioteca deve hardcodar essas características.
    """
    def __init__(self, market_id: str = "B3", asset_class: str = "EQUITY"):
        self.market_id = market_id
        self.asset_class = asset_class

    def build_market_profile(self, asset: str) -> Dict:
        """
        Gera os atributos estritos do mercado onde o ativo trafega.
        """
        # Em produção, essas regras virão de um banco de dados Institucional (MarketData Specs)
        is_b3_equity = (self.market_id == "B3" and self.asset_class == "EQUITY")
        
        session = SessionModel(
            market_open=time(10, 0),
            market_close=time(17, 0), # Pré-call de fechamento
            auction_end=time(17, 15)
        ) if is_b3_equity else SessionModel(time(9,0), time(18,0))

        tick = TickModel(tick_size=0.01, tick_value=0.01)
        lot = LotModel(standard_lot=100, min_lot=100, lot_step=100)
        cost = CostModel()

        constraints = MarketConstraintPack(
            max_slippage_bps=10.0,  # limite de tolerância em B3 Ações
            overnight_margin_multiplier=1.0 # Swing Trade requer 100% de margem no nosso modelo base
        )
        
        behavior = MarketBehaviorPack()
        exec_env = ExecutionEnvironmentClass(execution_venue="B3", routing_type="DMA2")

        benchmark_pack = [ProxyPack(primary_ticker="IBOV", correlation_expected=0.7, weight=1.0)]
        macro_pack = [
            ProxyPack(primary_ticker="DI1F27", correlation_expected=-0.3, weight=0.5),
            ProxyPack(primary_ticker="WDO$", correlation_expected=-0.4, weight=0.5)
        ]

        return {
            "sessionModel": session,
            "calendarModel": CalendarModel(),
            "costModel": cost,
            "lotModel": lot,
            "tickModel": tick,
            "benchmarkProxyPack": benchmark_pack,
            "macroProxyPack": macro_pack,
            "groupProxyPack": [], # Preenchido via query estendida de setores
            "MarketConstraintPack": constraints,
            "ExecutionEnvironmentClass": exec_env,
            "ProxyReliabilityScore": 0.95,
            "MarketBehaviorPack": behavior
        }
