import os
import sys
sys.path.append(os.getcwd())

from sqlalchemy import text
from src.core.database_manager import SovereignDatabaseManager
from dotenv import load_dotenv
import json

def run_audit():
    load_dotenv('infra/Config/.env')
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        print("=== INICIANDO AUDITORIA E RECLASSIFICACAO RETROATIVA DE SETUPS PROMOVIDOS ===")
        promoted = session.execute(text("SELECT id, variant_name, net_profit, max_drawdown, winrate, profit_factor, sharpe, is_promoted, parameters_json FROM quant.evolution_variants WHERE is_promoted = true")).fetchall()
        
        compliant = []
        non_compliant = []
        
        for p in promoted:
            v_id, name, net_profit, max_dd, winrate, pf, sharpe, is_prom, p_json = p
            
            proj_12m = p_json.get('metrics', {}).get('proj_12m', 0.0) if p_json and 'metrics' in p_json else net_profit
            wr_pct = winrate * 100 if winrate < 1.0 else winrate
            
            if pf >= 1.0 and wr_pct >= 60.0 and sharpe > 1.50 and proj_12m >= 40000:
                compliant.append((name, sharpe, wr_pct, proj_12m))
            else:
                rejection_reason = f"HARD GATE BREACH (RETROATIVE): Sharpe {sharpe:.2f}<1.5 OR Wr {wr_pct:.1f}%<60% OR Proj {proj_12m:.0f}<40k"
                non_compliant.append((name, sharpe, wr_pct, proj_12m, rejection_reason))
                
                session.execute(text("UPDATE quant.evolution_variants SET is_promoted = false, is_shortlisted = false, rejection_reason = :r WHERE id = :id"), {"r": rejection_reason, "id": v_id})

        session.commit()
        
        print(f"\n[SETUPS CONFORMES MANTIDOS COMO PROMOTED] : {len(compliant)}")
        for c in compliant:
            print(f" -> {c[0]} | Sharpe: {c[1]:.2f} | WR: {c[2]:.1f}% | Proj12M: R$ {c[3]:.2f}")
            
        print(f"\n[SETUPS NAO-CONFORMES REBAIXADOS] : {len(non_compliant)}")
        for c in non_compliant:
            print(f" -> {c[0]} [REBAIXADO] | {c[4]}")
        
if __name__ == '__main__':
    run_audit()
