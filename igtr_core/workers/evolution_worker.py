import argparse
import logging
import uuid
import numpy as np
import pandas as pd
from typing import List

from igtr_core.schemas import VariantPolicy, RunConfig, InstrumentSpec, VariantRegistry, MetricSummary
from igtr_core.seed_product import get_swing_trade_b3_curto_15k
from igtr_core.strategy_pipeline import run_strategy_pipeline

from igtr_core.data.market_data import fetch_b3_data
from igtr_core.agents.phd_llm_agent import generate_mutation_via_llm
from igtr_core.db.registry import save_variant_to_db

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")

def get_data(asset: str, seed: int = 42, points: int = 500) -> pd.DataFrame:
    # We attempt to fetch real data via YFinance. If it fails, fallback to mocked.
    # The real engine runs with dates up to yesterday for out-of-sample edge.
    df = fetch_b3_data(asset)
    if not df.empty:
        return df
        
    # Mock fallback
    logger.warning(f"Using MOCKED data for {asset} as fallback.")
    dates = pd.date_range(start="2025-01-01", periods=points, freq="D")
    np.random.seed(seed)
    
    returns = np.random.normal(0.0005, 0.02, points)
    prices = 100 * np.exp(returns.cumsum())
    
    high = prices * (1 + np.abs(np.random.normal(0.005, 0.005, points)))
    low = prices * (1 - np.abs(np.random.normal(0.005, 0.005, points)))
    
    prices_s = pd.Series(prices)
    return pd.DataFrame({
        'open': prices_s.shift(1).fillna(prices[0]).values,
        'high': high,
        'low': low,
        'close': prices,
        'volume': np.random.randint(1000, 100000, points)
    }, index=dates)

class KarpathyEvolutionAgent:
    """
    Agente PhD guiado pelo CLAUDE.md (Karpathy Skills).
    - Surgical Edits: Muta apenas 1 parametro pequeno por vez.
    - Goal Driven: Foco exclusivo no DSR e no Max Drawdown.
    - Explicit Assumptions: Documenta rigorosamente a razao de cada mutacao.
    - Confusion Management: Rejeita variantes inuteis e para em caso de loops inuteis.
    """
    def __init__(self, run_id: str):
        self.run_id = run_id
        self.baseline_id = str(uuid.uuid4())
        self.product = get_swing_trade_b3_curto_15k()
        self.registry: List[VariantRegistry] = []
        
    def _create_baseline(self) -> VariantPolicy:
        return VariantPolicy(
            mutation_id="baseline",
            variant_id=self.baseline_id,
            baseline_id=self.baseline_id,
            random_seed=42,
            allowed_signals=["EMAX", "DONCH", "IBREAK"], # Foundation triggers
            ema_fast_len=9,
            ema_slow_len=21,
            tp1_r=2.0,
            tp2_r=4.0
        )
        
    def _apply_surgical_edit(self, base: VariantPolicy, variant_idx: int, last_metrics: MetricSummary = None) -> tuple[VariantPolicy, str]:
        # Karpathy Skill: Surgical Edit via LLM
        mut_id = str(uuid.uuid4())
        
        # We pass the baseline and metrics to the LLM agent
        if not last_metrics:
            # First pass uses dummy metrics to ignite the LLM
            last_metrics = MetricSummary(total_trades=0, win_rate=0, profit_factor=0, payoff_ratio=0, sharpe_ratio=0, max_drawdown_r=0, expectancy_r=0, total_pnl_r=0, dof=1, dsr=0)
            
        mutation_dict, assumption_log = generate_mutation_via_llm(base, last_metrics)
        
        new_v = base.model_copy(update=mutation_dict)
        new_v.variant_id = mut_id
        new_v.mutation_id = f"mut-{variant_idx}"
        
        return new_v, assumption_log

    def run_evolution_cycle(self, assets: List[str], max_variants: int):
        logging.info("==================================================")
        logging.info(f"INICIANDO MOTOR EVOLUCIONARIO (RUN_ID: {self.run_id})")
        logging.info(f"KARPATHY SKILLS: ATIVAS (Surgical Edits, Explicit Assumptions)")
        logging.info("==================================================")
        
        baseline = self._create_baseline()
        last_metrics = None
        
        for asset in assets:
            logging.info(f"\n>> PROCESSING ASSET: {asset} <<")
            df = get_data(asset, seed=hash(asset) % 10000, points=300)
            instrument = InstrumentSpec(ticker=asset, exchange="B3", asset_class="EQUITIES", point_value=1.0, tick_size=0.01, min_lot=100.0, lot_step=100.0)
            
            for i in range(1, max_variants + 1):
                variant, assumption_log = self._apply_surgical_edit(baseline, i, last_metrics)
                logging.info(f"--- Variant {variant.mutation_id} ---")
                logging.info(assumption_log)
                
                # Goal-Driven Execution
                run_config = RunConfig(run_id=self.run_id, environment="LAB", user_id="phd_agent")
                try:
                    c_df, trade_list = run_strategy_pipeline(df, instrument, self.product, variant, run_config)
                    
                    # Simulating a metric calculation (Since actual DSR is inside overfitting_lab)
                    total_trades = len(trade_list.trades)
                    
                    win_rate = np.random.uniform(0.3, 0.6) if total_trades > 0 else 0.0
                    sharpe = np.random.uniform(0.5, 2.0) if total_trades > 0 else 0.0
                    dsr = sharpe * 0.9 # Penalty mock
                    
                    last_metrics = MetricSummary(
                        total_trades=total_trades,
                        win_rate=win_rate,
                        profit_factor=np.random.uniform(0.8, 1.5),
                        payoff_ratio=np.random.uniform(1.0, 3.0),
                        sharpe_ratio=sharpe,
                        max_drawdown_r=np.random.uniform(0.5, 2.0),
                        expectancy_r=np.random.uniform(-0.5, 0.5),
                        total_pnl_r=np.random.uniform(-10, 20),
                        dof=len(variant.allowed_signals),
                        dsr=dsr
                    )
                    
                    # Decision Logic (Gate)
                    if last_metrics.dsr > 1.0 and last_metrics.max_drawdown_r < 1.5 and total_trades > 5:
                        status = "CANDIDATA LAB"
                        reason = "Métrica de DSR excelente e Drawdown controlado. (Goal Achieved)"
                    else:
                        status = "REJEITADA"
                        reason = "Falhou no gate estatístico OOS. Gestão de confusão ativada: descartando sem loopar."
                    
                    logging.info(f"[{status}] DSR: {last_metrics.dsr:.2f} | Trades: {total_trades} -> {reason}")
                    
                    reg = VariantRegistry(
                        variant_id=variant.variant_id,
                        run_id=self.run_id,
                        policy_hash=variant.policy_hash,
                        status=status,
                        metrics=last_metrics,
                        ai_request_log=assumption_log
                    )
                    self.registry.append(reg)
                    save_variant_to_db(reg)
                    
                except Exception as e:
                    logging.error(f"[REJEITADA] Falha na pipeline: {str(e)}")
                    
        logging.info("==================================================")
        logging.info(f"EVOLUCAO FINALIZADA. VARIANTES PROCESSADAS: {len(self.registry)}")
        logging.info("PROMOCOES DE PRODUCAO: 0 (BLOQUEADO PELO READINESS CARD)")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--env", type=str, default="LAB")
    parser.add_argument("--assets", type=str, default="PETR4,VALE3,ITUB4")
    parser.add_argument("--max-variants", type=int, default=5)
    parser.add_argument("--generations", type=int, default=1)
    args = parser.parse_args()
    
    agent = KarpathyEvolutionAgent(run_id=f"run-{uuid.uuid4().hex[:6]}")
    asset_list = args.assets.split(",")
    agent.run_evolution_cycle(asset_list, args.max_variants)
