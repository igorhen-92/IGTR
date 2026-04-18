import math
import pandas as pd
from datetime import datetime
from src.services.analysis.regime_intelligence import RegimeIntelligence

class AllocationEngine:
    """
    IGTR Institutional Allocation Engine.
    Sizing institucional com min R$ 6.500 por ativo, max 3 ativos.
    """
    def __init__(self, min_capital_per_asset=6500.0, max_assets=3):
        self.min_capital_per_asset = min_capital_per_asset
        self.max_assets = max_assets
        self.lot_step = 100

    def calculate_ranking(self, signals: list, market_data_dfs: dict = None) -> list:
        """Ranking por quality_score. Regime ja foi aplicado antes."""
        if market_data_dfs is None: market_data_dfs = {}
        
        # Se regime nao foi aplicado antes (uso direto), aplicar aqui
        qualified = []
        for sig in signals:
            asset = sig.get("asset") or sig.get("ativo") or "UNK"
            setup_id = sig.get("setup_id") or sig.get("sinal_metodo")
            
            if sig.get("allocation_status") == "REJECTED_REGIME":
                continue
            
            if not sig.get("current_regime"):
                df = market_data_dfs.get(asset, pd.DataFrame())
                sig["current_regime"] = RegimeIntelligence.classify_regime(df)
                if setup_id and not RegimeIntelligence.get_setup_compatibility(setup_id, sig["current_regime"]):
                    sig["allocation_status"] = "REJECTED_REGIME_INCOMPATIBLE"
                    continue
            
            if not sig.get("allocation_status") or sig["allocation_status"] not in ["REJECTED_REGIME", "REJECTED_REGIME_INCOMPATIBLE"]:
                sig["allocation_status"] = "CANDIDATO"
            qualified.append(sig)
            
        qualified.sort(key=lambda x: x.get("quality_score", 0), reverse=True)
        return qualified

    def allocate_capital(self, ranked_signals: list) -> list:
        """Sizing Institucional (min R$ 6.500) com Deduplicação de Ativos."""
        allocated = []
        candidates = [s for s in ranked_signals if s.get("allocation_status") == "CANDIDATO"]
        
        selected_tickers = set()
        
        for sig in candidates:
            if len(allocated) >= self.max_assets:
                break
                
            asset = sig.get("asset", "").replace(".SA", "")
            if asset in selected_tickers:
                sig["allocation_status"] = "REJECTED_DUPLICATE_ASSET"
                continue
                
            entry = sig.get("entry_price", 0.0)
            if entry <= 0: continue
            
            qty_min = math.ceil(self.min_capital_per_asset / (entry * self.lot_step)) * self.lot_step
            capital_real = qty_min * entry
            
            stop = sig.get("stop_price", entry * 0.955)
            target = sig.get("target_price", entry * 1.085)
            risk_per_share = entry - stop
            
            sig.update({
                "allocation_status": "SELECIONADO",
                "quantidade_sugerida": int(qty_min),
                "capital_real_utilizado": round(capital_real, 2),
                "perda_maxima_estimada_real": round(qty_min * risk_per_share, 2),
                "ganho_potencial_estimado_real": round(qty_min * (target - entry), 2),
                "risk_reward_ratio_real": round((target - entry) / risk_per_share if risk_per_share > 0 else 0, 2)
            })
            allocated.append(sig)
            selected_tickers.add(asset)
            
        return allocated

    def calculate_allocation(self, signals: list, market_data_dfs: dict) -> list:
        ranked = self.calculate_ranking(signals, market_data_dfs)
        return self.allocate_capital(ranked)
