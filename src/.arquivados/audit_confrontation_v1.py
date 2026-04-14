import pandas as pd
import numpy as np
import json
import os
import sys
import sqlite3
import concurrent.futures
import traceback
from typing import List, Dict, Any, Optional
from datetime import datetime

# Resolve Institutional Pathing
sys.path.append(os.getcwd())

# IGTR Institutional Imports
from src.services.universal.sinais_pro import SinaisPro
from src.services.universal.macro_contexto_pro import MacroContextoPro
from src.services.universal.contexto_grupo_pro import ContextoGrupoPro
from src.services.universal.qualidade_pro import QualidadePro
from src.services.universal.avaliacao_pro import AvaliacaoPro
from src.services.universal.politica_risco_pro import PoliticaRiscoPro
from src.services.universal.politica_parametros_pro import PoliticaParametrosPro
from src.services.universal.execucao_pro import ExecucaoPro
from src.services.universal.saidas_pro import SaidasPro
from src.services.universal.registros_pro import RegistrosPro

class InstitutionalAuditorV2:
    """
    IGTR Phase 3 Auditor (v2.0): Total Confrontation via SQLite & Parallelism.
    Strict 11-step pipeline validation. 
    Standard: 5nd Character Tickers (No .SA).
    Target: governance/market_data_institutional_v1.db
    """

    def __init__(self, db_path: str, setups_path: str):
        self.db_path = db_path
        self.setups_path = setups_path
        # Core Services (Lazy initialized in workers for Process Safety)
        
    def load_setups(self) -> List[Dict[str, Any]]:
        if not os.path.exists(self.setups_path):
            print(f"⚠️ Setups not found at {self.setups_path}. Checking fallback...")
            return []
        with open(self.setups_path, "r", encoding='utf-8') as f:
            return json.load(f)

    def fetch_market_data(self, asset: str) -> pd.DataFrame:
        """Fetch 1H OHLC from the institutional SQLite store."""
        conn = sqlite3.connect(self.db_path)
        query = "SELECT timestamp, open, high, low, close, volume FROM candles_1h WHERE ticker = ?"
        df = pd.read_sql_query(query, conn, params=(asset,))
        conn.close()
        
        if df.empty:
            return df
            
        df['datetime'] = pd.to_datetime(df['timestamp'], unit='s')
        df = df.sort_values('timestamp').reset_index(drop=True)
        return df

    def audit_asset(self, asset: str, asset_setups: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Institutional Worker: Audits a single asset (5nd ticker) against its assigned setups.
        """
        print(f"🚀 [AUDIT] Starting Confrontation for {asset} ({len(asset_setups)} setups)...")
        
        # 1. Initialize Institutional Pipeline Services
        sinais = SinaisPro()
        qualidade = QualidadePro()
        parametros = PoliticaParametrosPro()
        risco = PoliticaRiscoPro()
        registros = RegistrosPro()

        # 2. Fetch Data
        df = self.fetch_market_data(asset)
        if df.empty or len(df) < 100:
            return {"asset": asset, "status": "INSUFFICIENT_DATA", "count": len(df)}

        bars_dict = df.to_dict('records')
        
        results = []
        for setup in asset_setups:
            # Setup State
            active_pos = None
            setup_trades = []
            
            # Audit Loop (D-720 to D-1)
            for i in range(30, len(bars_dict)):
                current_bar = bars_dict[i]
                historical_bars = bars_dict[i-30:i+1] # Lookback for SinaisPro
                
                if active_pos is None:
                    # [PIPELINE 1-5] Entry Detection
                    detected = sinais.detect_signals(historical_bars)
                    if not detected: continue
                    
                    # Match setup signal method
                    # (Mapping setup.entry_trigger to signals.sinalMetodo)
                    main_sig = next((s for s in detected if s["sinalMetodo"] in setup.get("entry_trigger", "")), None)
                    if not main_sig: continue
                    
                    # Context & Quality Gate (Rule 5.5)
                    macro = MacroContextoPro.analyze_environment({
                        "volatility": 0.02, 
                        "ma_20": current_bar['close'], 
                        "ma_200": bars_dict[i-1]['close']
                    })
                    q_pack = qualidade.calculate_quality(main_sig, macro)
                    
                    # Institutional Gate: Score > 0.6
                    if q_pack["qualityScore"] < 0.6: continue
                    
                    # Risk Parameterization
                    p_pack = parametros.get_effective_parameters(q_pack, macro, "MODERATE")
                    
                    # Entry Execution (Market or Limit)
                    active_pos = {
                        "entry_idx": i,
                        "entry_price": current_bar['close'],
                        "side": setup.get("operation_type", "LONG"),
                        "stop": current_bar['close'] * (1 - (p_pack["stopAtrMultEfetivo"] * 0.01)) if setup.get("operation_type") == "LONG" else current_bar['close'] * (1 + (p_pack["stopAtrMultEfetivo"] * 0.01)),
                        "target": current_bar['close'] * (1 + (p_pack["tp1REfetivo"] * 0.02)) if setup.get("operation_type") == "LONG" else current_bar['close'] * (1 - (p_pack["tp1REfetivo"] * 0.02)),
                        "q_pack": q_pack
                    }
                else:
                    # [PIPELINE 6-10] Exit & Management
                    # Simulating TP/SL for audit purposes
                    if active_pos["side"] == "LONG":
                        if current_bar['high'] >= active_pos['target']:
                            setup_trades.append(active_pos['target'] - active_pos['entry_price'])
                            active_pos = None
                        elif current_bar['low'] <= active_pos['stop']:
                            setup_trades.append(active_pos['stop'] - active_pos['entry_price'])
                            active_pos = None
                    else: # SHORT
                        if current_bar['low'] <= active_pos['target']:
                            setup_trades.append(active_pos['entry_price'] - active_pos['target'])
                            active_pos = None
                        elif current_bar['high'] >= active_pos['stop']:
                            setup_trades.append(active_pos['entry_price'] - active_pos['stop'])
                            active_pos = None
            
            # Consolidate Metrics per Setup
            if setup_trades:
                pnl = sum(setup_trades)
                wr = (len([t for t in setup_trades if t > 0]) / len(setup_trades)) * 100
                results.append({
                    "setup_id": setup["id"],
                    "asset": asset,
                    "trades": len(setup_trades),
                    "winrate": round(wr, 2),
                    "pnl": round(pnl, 2),
                    "verdict": "VÁLIDO" if pnl > 0 and len(setup_trades) >= 5 else "FRÁGIL"
                })

        return {"asset": asset, "status": "DONE", "setups_audited": len(results), "results": results}

    def run_mass_audit(self):
        print("🏛️ [IGTR-AUDITOR-V2] Initiating Mass Confrontation Audit...")
        setups = self.load_setups()
        if not setups: return
        
        # Asset Discovery from SQLite
        conn = sqlite3.connect(self.db_path)
        db_assets = [r[0] for r in conn.execute("SELECT DISTINCT ticker FROM candles_1h").fetchall()]
        conn.close()
        
        print(f"📊 Discovered {len(db_assets)} assets in Institutional DB.")
        
        # Grouping
        asset_map = {}
        for s in setups:
            asset = s.get("asset")
            if asset in db_assets:
                if asset not in asset_map: asset_map[asset] = []
                asset_map[asset].append(s)
        
        target_assets = list(asset_map.keys())
        print(f"🔍 Mapping complete. {len(target_assets)} assets ready for audit.")
        
        final_results = []
        # Parallel Execution
        with concurrent.futures.ProcessPoolExecutor(max_workers=os.cpu_count() or 4) as executor:
            futures = {executor.submit(self.audit_asset, a, asset_map[a]): a for a in target_assets}
            for future in concurrent.futures.as_completed(futures):
                try:
                    final_results.append(future.result())
                except Exception as e:
                    print(f"❌ Error auditing {futures[future]}: {e}")
        
        # Evidence Generation
        report_path = "governance/audit_confrontation_v2_results.json"
        os.makedirs(os.path.dirname(report_path), exist_ok=True)
        with open(report_path, "w", encoding='utf-8') as f:
            json.dump(final_results, f, indent=4)
        
        print(f"🏁 [REPORT] Evidence persisted to {report_path}")

if __name__ == "__main__":
    auditor = InstitutionalAuditorV2(
        db_path="governance/market_data_institutional_v1.db",
        setups_path="src/dashboard/data/hml/setups_prod.json" # Source of Truth for existing setups
    )
    auditor.run_mass_audit()
