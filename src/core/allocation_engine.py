import math
import pandas as pd
from datetime import datetime
from src.services.analysis.regime_intelligence import RegimeIntelligence

class AllocationEngine:
    """
    IGTR Institutional Allocation Engine.
    Sizing institucional com min R$ 6.500 por ativo, max 3 ativos.
    Limita ativamente o risco global em R$ 15.000 max e
    Limita a saturação de um único setor em 60% do total permitido.
    """
    
    SECTOR_MAP = {
        "PETR4": "OLEO_GAS", "PETR3": "OLEO_GAS", "PRIO3": "OLEO_GAS", "RRRP3": "OLEO_GAS",
        "VALE3": "MINERACAO", "CSNA3": "MINERACAO", "USIM5": "MINERACAO", "GGBR4": "MINERACAO",
        "ITUB4": "FINANCEIRO", "BBDC4": "FINANCEIRO", "BBAS3": "FINANCEIRO", "SANB11": "FINANCEIRO", "B3SA3": "FINANCEIRO",
        "ELET3": "UTILIDADE", "ELET6": "UTILIDADE", "CMIG4": "UTILIDADE", "CPLE6": "UTILIDADE",
        "WEGE3": "BENS_INDUSTRIAIS", "EMBR3": "BENS_INDUSTRIAIS",
        "RENT3": "CONSUMO_CICLICO", "LREN3": "CONSUMO_CICLICO", "MGLU3": "CONSUMO_CICLICO",
        "SUZB3": "MATERIAIS", "KLBN11": "MATERIAIS", "JBSS3": "CONSUMO_NAO_CICLICO", "ABEV3": "CONSUMO_NAO_CICLICO"
    }
    
    def __init__(self, min_capital_per_asset=6500.0, max_assets=3, max_total_capital=15000.0, sector_max_exposure_pct=0.60, db_manager=None):
        self.min_capital_per_asset = min_capital_per_asset
        self.max_assets = max_assets
        self.max_total_capital = max_total_capital
        self.sector_max_exposure_pct = sector_max_exposure_pct
        self.max_capital_per_sector = self.max_total_capital * self.sector_max_exposure_pct
        self.lot_step = 100
        self.db_manager = db_manager
        self.dynamic_sector_map = {}
        if self.db_manager:
            self._load_sectors_from_db()

    def _load_sectors_from_db(self):
        try:
            session = self.db_manager.get_session()
            # Explicit import to avoid circular dependency
            from src.models.market import Instrument
            instruments = session.query(Instrument).all()
            for inst in instruments:
                if inst.sector:
                    self.dynamic_sector_map[inst.ticker.replace(".SA", "")] = inst.sector
            session.close()
        except Exception as e:
            print(f"[AllocationEngine] Falha ao injetar mapa setorial DB: {e}")

    def get_sector(self, asset: str) -> str:
        if self.dynamic_sector_map and asset in self.dynamic_sector_map:
            return self.dynamic_sector_map[asset]
        return self.SECTOR_MAP.get(asset, "OUTROS")

    def calculate_ranking(self, signals: list, market_data_dfs: dict = None) -> list:
        """Ranking por quality_score. Regime ja foi aplicado antes."""
        if market_data_dfs is None: market_data_dfs = {}
        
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

    def allocate_capital(self, ranked_signals: list, market_data_dfs: dict = None) -> list:
        """Sizing Institucional (min R$ 6.500) com Teto Maximo Global (15k), Máxima Saturação Setorial (60%) e Correlação Cruzada."""
        allocated = []
        candidates = [s for s in ranked_signals if s.get("allocation_status") == "CANDIDATO"]
        if market_data_dfs is None: market_data_dfs = {}
        
        selected_tickers = set()
        consumed_capital = 0.0
        consumed_by_sector = {}
        
        for sig in candidates:
            if len(allocated) >= self.max_assets:
                break
                
            asset = sig.get("asset", "").replace(".SA", "")
            if asset in selected_tickers:
                sig["allocation_status"] = "REJECTED_DUPLICATE_ASSET"
                continue
                
            # --- QUANT ESCALA: TAIL RISK COPULAS CROSS-CHECK ---
            if market_data_dfs and asset in market_data_dfs:
                rejected_by_tail = False
                df_asset = market_data_dfs[asset]
                if not df_asset.empty and 'close' in df_asset.columns:
                    returns_asset = df_asset['close'].pct_change().dropna()
                    
                    try:
                        from src.core.quant.tail_risk_lab import TailRiskCopulaLab
                        copula_lab = TailRiskCopulaLab()
                        
                        for selected_asset in selected_tickers:
                            if selected_asset in market_data_dfs:
                                df_sel = market_data_dfs[selected_asset]
                                if not df_sel.empty and 'close' in df_sel.columns:
                                    returns_sel = df_sel['close'].pct_change().dropna()
                                    
                                    eval_res = copula_lab.evaluate_pair(returns_asset, returns_sel, selected_asset, asset)
                                    if eval_res["status"] == "REJECTED_TAIL_CORRELATION":
                                        sig["allocation_status"] = "REJECTED_TAIL_CORRELATION"
                                        sig["tail_correlation"] = eval_res["value"]
                                        rejected_by_tail = True
                                        break
                    except ImportError:
                        pass # Falha silenciosa pra manter loop vivo em caso de library loss

                if rejected_by_tail:
                    continue
            # ----------------------------------------

            entry = sig.get("entry_price", 0.0)
            if entry <= 0: continue
            
            qty_min = math.ceil(self.min_capital_per_asset / (entry * self.lot_step)) * self.lot_step
            capital_real = qty_min * entry
            
            if consumed_capital + capital_real > self.max_total_capital:
                sig["allocation_status"] = "REJECTED_GLOBAL_LIMIT"
                continue
                
            sector = self.get_sector(asset)
            current_sector_exposure = consumed_by_sector.get(sector, 0.0)
            if current_sector_exposure + capital_real > self.max_capital_per_sector:
                sig["allocation_status"] = "REJECTED_SECTOR_SATURATION"
                continue
            
            stop = sig.get("stop_price", entry * 0.955)
            target = sig.get("target_price", entry * 1.085)
            risk_per_share = entry - stop
            
            # V10 SPILLOVER RULE: Lucros Nominais Projetados ou Históricos Excedentes movem para Reserva
            expected_profit = round(qty_min * (target - entry), 2)
            hist_profit = sig.get("net_profit", 0)
            
            # Avalia qual usar como baseline de spillover.
            baseline_profit = expected_profit if expected_profit > hist_profit else hist_profit
            spillover_amount = 0.0
            
            if baseline_profit > 15000.0:
                spillover_amount = baseline_profit - 15000.0
                expected_profit = 15000.0 # Teto maximo apropriado para o risco local.
                
                # Despachar para banco quant.reserve_funds se engine tiver DB Manager
                if self.db_manager:
                    try:
                        from src.core.database_manager import ReserveFunds
                        import uuid
                        session = self.db_manager.get_session()
                        
                        # Find existing reserve total to update
                        last_res = session.query(ReserveFunds).order_by(ReserveFunds.id.desc()).first()
                        last_total = last_res.total_reserve_post if last_res else 0.0
                        
                        rf = ReserveFunds(
                            decision_id=sig.get("setup_id", f"SPILL-{uuid.uuid4().hex[:6]}"),
                            spillover_amount=spillover_amount,
                            reason=f"Excesso de PnL ({baseline_profit} > 15K limit) em {asset}",
                            total_reserve_post=last_total + spillover_amount
                        )
                        session.add(rf)
                        session.commit()
                        session.close()
                    except Exception as e:
                        print(f"FAILED TO EXECUTE SPILLOVER ORM: {e}")
            
            sig.update({
                "allocation_status": "SELECIONADO",
                "quantidade_sugerida": int(qty_min),
                "capital_real_utilizado": round(capital_real, 2),
                "perda_maxima_estimada_real": round(qty_min * risk_per_share, 2),
                "ganho_potencial_estimado_real": expected_profit,
                "spillover_fundos_reservados": spillover_amount,
                "risk_reward_ratio_real": round((target - entry) / risk_per_share if risk_per_share > 0 else 0, 2),
                "sector": sector
            })
            allocated.append(sig)
            selected_tickers.add(asset)
            consumed_capital += capital_real
            consumed_by_sector[sector] = current_sector_exposure + capital_real
            
        return allocated

    def calculate_allocation(self, signals: list, market_data_dfs: dict) -> list:
        ranked = self.calculate_ranking(signals, market_data_dfs)
        return self.allocate_capital(ranked, market_data_dfs)
