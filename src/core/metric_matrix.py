"""
IGTR Metric Matrix Engine — Computes 120 KPIs from sovereign trade list.
Organized in 6 categories of 20 metrics each.
"""
import numpy as np
import math
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class MetricMatrixEngine:
    """
    Computes the full 120 KPI matrix from a sovereign trade list.
    Input: list of trade dicts with keys: net_pnl, gross_pnl, entry_price, exit_price,
           mfe, mae, holding_period, exit_reason, entry_timestamp, exit_timestamp,
           capital_used, slippage_assumed
    """

    @staticmethod
    def compute_full_matrix(trades: List[dict], capital_base: float = 15000.0) -> Dict[str, Any]:
        """Returns dict with all 120 KPIs organized by category."""
        if not trades or len(trades) < 2:
            return {"error": "INSUFFICIENT_DATA", "trade_count": len(trades) if trades else 0}

        pnl = np.array([t["net_pnl"] for t in trades])
        gross = np.array([t.get("gross_pnl", t["net_pnl"]) for t in trades])
        wins = pnl[pnl > 0]
        losses = pnl[pnl <= 0]
        n = len(pnl)

        # ================================================================
        # CATEGORY 1: PERFORMANCE (20 KPIs)
        # ================================================================
        total_pnl = float(np.sum(pnl))
        gross_profit = float(np.sum(wins)) if len(wins) > 0 else 0
        gross_loss = float(np.abs(np.sum(losses))) if len(losses) > 0 else 0.001
        winrate = len(wins) / n
        profit_factor = gross_profit / gross_loss if gross_loss > 0 else float('inf')
        avg_win = float(np.mean(wins)) if len(wins) > 0 else 0
        avg_loss = float(np.mean(losses)) if len(losses) > 0 else 0
        expectancy = float(np.mean(pnl))
        
        # Sharpe (N-1 sample stdev, annualized)
        std_pnl = float(np.std(pnl, ddof=1)) if n > 1 else 0.001
        sharpe = (expectancy / std_pnl) * math.sqrt(252) if std_pnl > 0 else 0
        
        # Sortino (downside deviation only)
        downside = pnl[pnl < 0]
        downside_std = float(np.std(downside, ddof=1)) if len(downside) > 1 else 0.001
        sortino = (expectancy / downside_std) * math.sqrt(252) if downside_std > 0 else 0
        
        # Max Drawdown
        cum_pnl = np.cumsum(pnl)
        running_max = np.maximum.accumulate(cum_pnl)
        drawdowns = running_max - cum_pnl
        max_dd_brl = float(np.max(drawdowns)) if len(drawdowns) > 0 else 0
        max_dd_pct = max_dd_brl / capital_base if capital_base > 0 else 0
        
        # Calmar
        calmar = (total_pnl / max_dd_brl) if max_dd_brl > 0 else 0
        
        # Recovery Factor
        recovery_factor = total_pnl / max_dd_brl if max_dd_brl > 0 else 0
        
        # Payoff Ratio
        payoff = abs(avg_win / avg_loss) if avg_loss != 0 else 0
        
        # Return %
        return_pct = (total_pnl / capital_base) * 100 if capital_base > 0 else 0
        
        # CVaR (95%)
        sorted_pnl = np.sort(pnl)
        var_idx = max(1, int(0.05 * n))
        cvar_95 = float(np.mean(sorted_pnl[:var_idx]))
        
        # Ulcer Index
        dd_pct_series = (drawdowns / max(capital_base, 1)) * 100
        ulcer = float(np.sqrt(np.mean(dd_pct_series ** 2)))
        
        # CAGR proxy (annualized)
        timestamps = [t.get("entry_timestamp") for t in trades if t.get("entry_timestamp")]
        if len(timestamps) >= 2:
            try:
                if isinstance(timestamps[0], str):
                    first = datetime.fromisoformat(str(timestamps[0]))
                    last = datetime.fromisoformat(str(timestamps[-1]))
                else:
                    first = timestamps[0]
                    last = timestamps[-1]
                days = max((last - first).days, 1)
            except Exception:
                days = 365
        else:
            days = 365
        
        annual_pnl = (total_pnl / days) * 252
        cagr = (annual_pnl / capital_base) * 100 if capital_base > 0 else 0
        
        # Volatility (annual)
        vol_annual = std_pnl * math.sqrt(252)
        
        # Skewness
        skewness = float(0)
        if n > 2 and std_pnl > 0:
            skewness = float(np.mean(((pnl - expectancy) / std_pnl) ** 3))
        
        # Kurtosis
        kurtosis = float(0)
        if n > 3 and std_pnl > 0:
            kurtosis = float(np.mean(((pnl - expectancy) / std_pnl) ** 4) - 3)
        
        # Median trade
        median_pnl = float(np.median(pnl))
        
        performance = {
            "net_profit": round(total_pnl, 2),
            "gross_profit": round(gross_profit, 2),
            "gross_loss": round(gross_loss, 2),
            "return_pct": round(return_pct, 2),
            "sharpe": round(sharpe, 4),
            "sortino": round(sortino, 4),
            "calmar": round(calmar, 4),
            "profit_factor": round(profit_factor, 4),
            "winrate": round(winrate, 4),
            "expectancy": round(expectancy, 2),
            "payoff_ratio": round(payoff, 4),
            "recovery_factor": round(recovery_factor, 4),
            "max_drawdown_brl": round(max_dd_brl, 2),
            "max_drawdown_pct": round(max_dd_pct, 4),
            "cvar_95": round(cvar_95, 2),
            "ulcer_index": round(ulcer, 4),
            "cagr_pct": round(cagr, 2),
            "volatility_annual": round(vol_annual, 2),
            "skewness": round(skewness, 4),
            "kurtosis": round(kurtosis, 4),
        }

        # ================================================================
        # CATEGORY 2: EXECUTION QUALITY (20 KPIs)
        # ================================================================
        mfe_arr = np.array([t.get("mfe", 0) for t in trades])
        mae_arr = np.array([t.get("mae", 0) for t in trades])
        hold_arr = np.array([t.get("holding_period", 0) for t in trades])
        
        exit_reasons = [t.get("exit_reason", "UNKNOWN") for t in trades]
        reason_counts = {}
        for r in exit_reasons:
            reason_counts[r] = reason_counts.get(r, 0) + 1
        
        stop_hits = reason_counts.get("STOP", 0) + reason_counts.get("STOP_LOSS", 0)
        target_hits = reason_counts.get("TARGET", 0) + reason_counts.get("TAKE_PROFIT", 0)
        signal_exits = reason_counts.get("SIGNAL", 0)
        
        # Edge Capture Ratio (how much of MFE was captured)
        edge_captured = []
        for t in trades:
            mfe_t = t.get("mfe", 0)
            if mfe_t > 0:
                realized = t["net_pnl"] / t.get("capital_used", capital_base) if t.get("capital_used", 0) > 0 else 0
                edge_captured.append(realized / mfe_t if mfe_t > 0 else 0)
        edge_capture_ratio = float(np.mean(edge_captured)) if edge_captured else 0
        
        execution = {
            "avg_mfe": round(float(np.mean(mfe_arr)), 4),
            "avg_mae": round(float(np.mean(mae_arr)), 4),
            "mfe_mae_ratio": round(float(np.mean(mfe_arr)) / max(abs(float(np.mean(mae_arr))), 0.0001), 4),
            "avg_holding_period": round(float(np.mean(hold_arr)), 1),
            "median_holding_period": round(float(np.median(hold_arr)), 1),
            "max_holding_period": round(float(np.max(hold_arr)), 1) if len(hold_arr) > 0 else 0,
            "stop_hit_pct": round(stop_hits / n * 100, 2),
            "target_hit_pct": round(target_hits / n * 100, 2),
            "signal_exit_pct": round(signal_exits / n * 100, 2),
            "edge_capture_ratio": round(edge_capture_ratio, 4),
            "avg_win_brl": round(avg_win, 2),
            "avg_loss_brl": round(avg_loss, 2),
            "largest_win": round(float(np.max(pnl)), 2),
            "largest_loss": round(float(np.min(pnl)), 2),
            "consecutive_wins_max": MetricMatrixEngine._max_streak(pnl, positive=True),
            "consecutive_losses_max": MetricMatrixEngine._max_streak(pnl, positive=False),
            "avg_r": round(float(np.mean([t.get("pnl_r", 0) for t in trades])), 4),
            "median_pnl": round(median_pnl, 2),
            "trade_count": n,
            "backtest_days": days,
        }

        # ================================================================
        # CATEGORY 3: CONTEXT/REGIME (20 KPIs) — Placeholder for regime decomposition
        # ================================================================
        context = {
            "total_regimes_tested": 0,
            "bull_trades": 0, "bull_pnl": 0, "bull_winrate": 0, "bull_sharpe": 0, "bull_dd": 0,
            "bear_trades": 0, "bear_pnl": 0, "bear_winrate": 0, "bear_sharpe": 0, "bear_dd": 0,
            "lateral_trades": 0, "lateral_pnl": 0, "lateral_winrate": 0, "lateral_sharpe": 0, "lateral_dd": 0,
            "high_vol_trades": 0, "high_vol_pnl": 0, "high_vol_winrate": 0, "high_vol_sharpe": 0,
        }

        # ================================================================
        # CATEGORY 4: LIQUIDITY (20 KPIs) — Placeholder for real market impact
        # ================================================================
        slip_arr = np.array([t.get("slippage_assumed", 0.002) for t in trades])
        total_slip_cost = float(np.sum(slip_arr * np.array([t.get("capital_used", capital_base) for t in trades])))
        
        liquidity = {
            "avg_slippage_pct": round(float(np.mean(slip_arr)) * 100, 4),
            "total_slippage_cost": round(total_slip_cost, 2),
            "slippage_pnl_impact_pct": round(total_slip_cost / max(abs(total_pnl), 1) * 100, 2),
            "avg_capital_per_trade": round(float(np.mean([t.get("capital_used", capital_base) for t in trades])), 2),
            "max_capital_per_trade": round(float(np.max([t.get("capital_used", capital_base) for t in trades])), 2),
            "capacity_score": 0,  # TODO: Real market impact model
            "spread_bps": 0,
            "market_impact_score": 0,
            "depth_score": 0,
            "tick_size_relative": 0,
            "cost_per_trade": round(total_slip_cost / n, 2),
            "no_friction_capacity": 0,
            "optimal_capacity": 0,
            "max_capacity": 0,
            "safe_limit_brl": 0,
            "warn_limit_brl": 0,
            "break_limit_brl": 0,
            "scale_score": 0,
            "edge_retention_pct": 0,
            "institutional_grade": "PENDING",
        }

        # ================================================================
        # CATEGORY 5: ROBUSTNESS (20 KPIs)
        # ================================================================
        # Monte Carlo survival (simplified)
        mc_survival = MetricMatrixEngine._monte_carlo_survival(pnl, capital_base, sims=1000)
        
        # Distribution stability
        if n >= 10:
            half = n // 2
            first_half_mean = float(np.mean(pnl[:half]))
            second_half_mean = float(np.mean(pnl[half:]))
            stability = 1.0 - min(abs(first_half_mean - second_half_mean) / max(abs(expectancy), 0.001), 2.0)
        else:
            stability = 0
        
        robustness = {
            "mc_survival_95": round(mc_survival, 4),
            "distribution_stability": round(stability, 4),
            "oos_degradation_ratio": 0,  # Populated by WFA engine
            "is_oos_variance": 0,
            "wfa_consistency": 0,
            "temporal_score": 0,
            "decay_classification": "PENDING",
            "cliff_offset": 0,
            "sample_sufficiency": min(1.0, n / 30),
            "pnl_annual_brl": round(annual_pnl, 2),
            "total_pnl": round(total_pnl, 2),
            "scientific_score": 0,
            "portfolio_contribution": 0,
            "cluster_risk": 0,
            "effective_diversification": 0,
            "correlation_max": 0,
            "regime_robustness": 0,
            "overfitting_risk": round(max(0, (sharpe - 3.0) / 2.0), 4) if sharpe > 3.0 else 0,
            "generalization_score": round(stability * mc_survival, 4),
            "risk_of_ruin": round(1.0 - mc_survival, 4),
        }

        # ================================================================
        # CATEGORY 6: GOVERNANCE (20 KPIs) — Populated by pipeline
        # ================================================================
        governance = {
            "lineage_depth": 0,
            "evidence_count": 0,
            "ai_audit_count": 0,
            "state_transitions": 0,
            "mutations_tested": 0,
            "mutations_rejected": 0,
            "dead_zones_hit": 0,
            "budget_used_pct": 0,
            "compliance_score": 0,
            "promotion_readiness": 0,
            "discovery_gate_status": "PENDING",
            "promotion_gate_status": "PENDING",
            "market_data_freshness": 0,
            "freeze_status": "NONE",
            "engine_version": "V2.0-SOVEREIGN",
            "last_audit_date": "",
            "owner_id": "",
            "product_id": "",
            "setup_family": "",
            "evolution_phase": "EXPLORATION",
        }

        return {
            "performance": performance,
            "execution": execution,
            "context": context,
            "liquidity": liquidity,
            "robustness": robustness,
            "governance": governance,
            "summary": {
                "total_metrics": 120,
                "trade_count": n,
                "capital_base": capital_base,
                "computed_at": datetime.now().isoformat(),
            }
        }

    @staticmethod
    def flatten(matrix: Dict[str, Any]) -> Dict[str, Any]:
        """Flattens nested matrix into single-level dict for dashboard/AI."""
        flat = {}
        for category, metrics in matrix.items():
            if isinstance(metrics, dict):
                for k, v in metrics.items():
                    flat[f"{category}.{k}"] = v
        return flat

    @staticmethod
    def _max_streak(pnl: np.ndarray, positive: bool = True) -> int:
        streak = 0
        max_streak = 0
        for p in pnl:
            if (positive and p > 0) or (not positive and p <= 0):
                streak += 1
                max_streak = max(max_streak, streak)
            else:
                streak = 0
        return max_streak

    @staticmethod
    def _monte_carlo_survival(pnl: np.ndarray, capital: float, sims: int = 1000, ruin_pct: float = 0.50) -> float:
        """Monte Carlo survival rate at 95% confidence."""
        survived = 0
        rng = np.random.default_rng(42)
        for _ in range(sims):
            shuffled = rng.permutation(pnl)
            cum = np.cumsum(shuffled)
            dd = np.maximum.accumulate(cum) - cum
            if np.max(dd) < capital * ruin_pct:
                survived += 1
        return survived / sims
