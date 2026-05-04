import pandas as pd
import numpy as np
from typing import Tuple
from uuid import uuid4
from datetime import datetime

from igtr_core.schemas import InstrumentSpec, ProductPolicy, SetupPolicy, TradeList, TradeRecord, RunConfig
from igtr_core.libs_pro.contexto_pro import calculate_context
from igtr_core.libs_pro.sinais_pro import generate_signals
from igtr_core.libs_pro.qualidade_pro import apply_quality_filters
from igtr_core.libs_pro.politica_risco_pro import calculate_position_size

def run_strategy_pipeline(
    df: pd.DataFrame, 
    instrument: InstrumentSpec, 
    product: ProductPolicy, 
    setup: SetupPolicy,
    run_config: RunConfig
) -> Tuple[pd.DataFrame, TradeList]:
    
    # 1. Contexto
    c = calculate_context(df)
    
    # 2. Sinais
    c = generate_signals(c, setup)
    
    # 3. Filtros & Avaliador
    c = apply_quality_filters(c, setup)
    
    # Pre-allocate TradeList
    trade_records = []
    
    # State Machine Variables
    in_position = False
    entry_price = 0.0
    stop_price = 0.0
    tp1_price = 0.0
    tp2_price = 0.0
    qty = 0.0
    side = 0
    trade_data = {}
    
    # Fast iteration
    for i in range(1, len(c)):
        row = c.iloc[i]
        prev_row = c.iloc[i-1]
        
        # Check Exits if in position
        if in_position:
            high = row['high']
            low = row['low']
            
            hit_stop = False
            hit_tp2 = False
            exit_price = 0.0
            exit_tag = ""
            
            # Trailing Logic (ATR based)
            trail_dist = prev_row['atr14'] * setup.trail_atr_mult
            
            if side == 1:
                # Update MFE
                trade_data['mfe'] = max(trade_data['mfe'], high - entry_price)
                trade_data['mae'] = max(trade_data['mae'], entry_price - low)
                
                # Trailing Stop & Lock Profit
                if trade_data['mfe'] > abs(entry_price - trade_data['stop_initial']) * 1.5:
                    # Lock at BE + something
                    stop_price = max(stop_price, entry_price + (instrument.tick_size * 2))
                
                # Dynamic Trailing
                stop_price = max(stop_price, high - trail_dist)
                
                if low <= stop_price:
                    hit_stop = True
                    exit_price = stop_price
                    exit_tag = "X_STOP"
                elif high >= tp2_price:
                    hit_tp2 = True
                    exit_price = tp2_price
                    exit_tag = "X_TP2"
                    
            elif side == -1:
                trade_data['mfe'] = max(trade_data['mfe'], entry_price - low)
                trade_data['mae'] = max(trade_data['mae'], high - entry_price)
                
                if trade_data['mfe'] > abs(entry_price - trade_data['stop_initial']) * 1.5:
                    stop_price = min(stop_price, entry_price - (instrument.tick_size * 2))
                
                stop_price = min(stop_price, low + trail_dist)
                
                if high >= stop_price:
                    hit_stop = True
                    exit_price = stop_price
                    exit_tag = "X_STOP"
                elif low <= tp2_price:
                    hit_tp2 = True
                    exit_price = tp2_price
                    exit_tag = "X_TP2"
            
            trade_data['bars_held'] += 1
            
            # Exhaustion Exit
            if trade_data['bars_held'] >= 10 and trade_data['mfe'] < abs(entry_price - trade_data['stop_initial']) * 0.5:
                hit_stop = True
                exit_price = row['close']
                exit_tag = "X_EXHAUST"
            
            if hit_stop or hit_tp2:
                in_position = False
                
                slip = instrument.slippage_ticks_default * instrument.tick_size
                if exit_tag in ["X_STOP", "X_EXHAUST"]:
                    exit_price = exit_price - slip if side == 1 else exit_price + slip
                else:
                    exit_price = exit_price 
                    
                pnl = (exit_price - entry_price) * side * qty * instrument.point_value
                r_unit = abs(entry_price - trade_data['stop_initial'])
                
                mfe_r = trade_data['mfe'] / r_unit if r_unit > 0 else 0
                mae_r = trade_data['mae'] / r_unit if r_unit > 0 else 0
                pnl_r = ((exit_price - entry_price) * side) / r_unit if r_unit > 0 else 0
                
                tr = TradeRecord(
                    trade_id=str(uuid4()),
                    setup_policy_hash=setup.policy_hash,
                    product_id=product.product_id,
                    instrument_id=instrument.ticker,
                    ticker=instrument.ticker,
                    side=side,
                    entry_time=trade_data['entry_time'],
                    entry_price=entry_price,
                    exit_time=row.name,
                    exit_price=exit_price,
                    entry_signal=trade_data['entry_tag'],
                    entry_tag=trade_data['entry_tag'],
                    regime_entry=trade_data['regime_entry'],
                    regime_exit=row['regime'],
                    context_score_entry=trade_data['context_score_entry'],
                    quality_score_entry=trade_data['quality_score_entry'],
                    risk_size=qty,
                    stop_initial=trade_data['stop_initial'],
                    tp1=tp1_price,
                    tp2=tp2_price,
                    mfe=trade_data['mfe'],
                    mae=trade_data['mae'],
                    mfe_r=mfe_r,
                    mae_r=mae_r,
                    pnl=pnl,
                    pnl_r=pnl_r,
                    exit_tag=exit_tag,
                    exit_reason="HIT",
                    bars_held=trade_data['bars_held'],
                    cost_estimated=instrument.commission_fixed * 2,
                    slippage_estimated=slip,
                    run_id=run_config.run_id
                )
                trade_records.append(tr)
                continue
                
        # Check Entries if NOT in position
        if not in_position:
            sig_side = row['exec_signal_side']
            if sig_side != 0:
                qual_score = row['exec_quality_score']
                reg_prev = prev_row['regime']
                
                if qual_score >= setup.score_min and reg_prev in setup.allowed_regimes and reg_prev not in setup.blocked_regimes:
                    entry_price = row['open']
                    
                    slip = instrument.slippage_ticks_default * instrument.tick_size
                    entry_price = entry_price + slip if sig_side == 1 else entry_price - slip
                    
                    stop_price = row['exec_signal_stop']
                    risk_dist = abs(entry_price - stop_price)
                    
                    if risk_dist > 0:
                        qty = calculate_position_size(product, instrument, entry_price, stop_price, qual_score)
                        
                        if qty > 0:
                            in_position = True
                            side = sig_side
                            
                            tp1_dist = risk_dist * setup.tp1_r
                            tp2_dist = risk_dist * setup.tp2_r
                            
                            tp1_price = entry_price + tp1_dist if side == 1 else entry_price - tp1_dist
                            tp2_price = entry_price + tp2_dist if side == 1 else entry_price - tp2_dist
                            
                            trade_data = {
                                'entry_time': row.name,
                                'entry_tag': row['exec_signal_tag'],
                                'regime_entry': reg_prev,
                                'context_score_entry': prev_row['context_score'],
                                'quality_score_entry': qual_score,
                                'stop_initial': stop_price,
                                'mfe': 0.0,
                                'mae': 0.0,
                                'bars_held': 0
                            }
    
    return c, TradeList(trades=trade_records)
