from typing import Dict, Any, List
import pandas as pd
from datetime import datetime
import uuid

from src.core.contracts_v2 import SystemMetadata
from src.services.universal.sinais_pro import SinaisPro
from src.services.universal.macro_contexto_pro import MacroContextoPro
from src.services.universal.contexto_grupo_pro import ContextoGrupoPro
from src.services.universal.contexto_pro_v2 import ContextoProV2
from src.services.universal.qualidade_pro import QualidadePro
from src.services.universal.avaliacao_pro import AvaliacaoPro
from src.services.universal.politica_risco_pro import PoliticaRiscoPro
from src.services.universal.politica_parametros_pro import PoliticaParametrosPro
from src.services.universal.execucao_pro import ExecucaoPro
from src.services.universal.saidas_pro import SaidasPro
from src.services.universal.registros_pro import RegistrosPro

class UniversalBlueprintOrchestrator:
    """
    IGTR Universal Orchestrator.
    Mandatory Order: 1-11 (Blueprint Universal).
    Goal: Hard Reality Evidence + Auditability.
    """

    def __init__(self, audit_id: str = None):
        self.audit_id = audit_id or f"AUDIT-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
        self.version = "3.0.0-GOLD"

    def run_full_blueprint_cycle(self, 
                                 asset: str, 
                                 setup_id: str, 
                                 market_data_df: pd.DataFrame,
                                 portfolio_snapshot: Dict[str, Any],
                                 risk_limits: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes the mandatory 11-step sequence.
        """
        print(f"[ORCHESTRATOR] Starting Universal Blueprint Cycle: {self.audit_id} | {asset}")
        
        # 0. Metadata SSOT
        metadata = SystemMetadata(
            audit_id=self.audit_id,
            owner="IGTR_ALGO_HOUSE",
            engine_version=self.version,
            environment="PRODUCTION_GO"
        )
        
        evidence_pack = {}
        
        try:
            # 1. SinaisPro
            sp = SinaisPro(metadata=metadata)
            # detect_signals converts bars to signals
            bars = market_data_df.tail(100).to_dict('records')
            signals = sp.detect_signals(bars)
            evidence_pack["step_1"] = signals[0] if signals else {"status": "NO_SIGNAL"}
            
            if not signals:
                print(f"[STEP 1] No signals detected for {asset}. Aborting cycle.")
                return {"status": "NO_SIGNAL", "audit_id": self.audit_id}

            signal = signals[0]

            # 2. MacroContextoPro
            # Using simple metrics for now
            metrics = {
                "volatility": market_data_df['close'].pct_change().std(),
                "ma_20": market_data_df['close'].rolling(20).mean().iloc[-1],
                "ma_200": market_data_df['close'].rolling(200).mean().iloc[-1]
            }
            mcp = MacroContextoPro(metadata=metadata)
            evidence_pack["step_2"] = mcp.execute(metrics)

            # 3. ContextoGrupoPro
            cgp = ContextoGrupoPro(metadata=metadata, asset_ticker=asset, group_tickers=[asset]) # Placeholder group
            evidence_pack["step_3"] = cgp.execute({asset: market_data_df}, int(market_data_df['timestamp'].iloc[-1]))

            # 4. ContextoPro (V2)
            cpv2 = ContextoProV2(metadata=metadata, df=market_data_df)
            evidence_pack["step_4"] = cpv2.execute(len(market_data_df) - 1)

            # 5. QualidadePro
            qp = QualidadePro(metadata=metadata)
            evidence_pack["step_5"] = qp.execute(evidence_pack["step_1"], evidence_pack["step_4"])

            # 6. AvaliacaoPro
            ap = AvaliacaoPro(metadata=metadata)
            evidence_pack["step_6"] = ap.execute(evidence_pack["step_5"], evidence_pack["step_4"])

            # 7. PoliticaRiscoPro
            prp = PoliticaRiscoPro(metadata=metadata)
            evidence_pack["step_7"] = prp.execute(portfolio_snapshot, risk_limits)

            # 8. PoliticaParametrosPro
            ppp = PoliticaParametrosPro(metadata=metadata)
            evidence_pack["step_8"] = ppp.execute(evidence_pack["step_5"], 
                                                  evidence_pack["step_4"], 
                                                  evidence_pack["step_6"]["tradeMode"])

            # 9. ExecucaoPro
            entry_price = market_data_df['close'].iloc[-1]
            ep = ExecucaoPro(metadata=metadata, trade_id=self.audit_id, entry_price=entry_price, qty=100)
            evidence_pack["step_9"] = ep.execute()

            # 10. SaidasPro
            sap = SaidasPro(metadata=metadata)
            evidence_pack["step_10"] = sap.execute(evidence_pack["step_9"], {"price": entry_price})

            # 11. RegistrosPro (PERSISTENCE)
            rp = RegistrosPro(metadata=metadata)
            evidence_pack["step_11"] = rp.execute(self.audit_id, asset, setup_id, evidence_pack)

            print(f"[ORCHESTRATOR] Cycle Complete and Audited: {self.audit_id}")
            return {
                "status": "SUCCESS",
                "audit_id": self.audit_id,
                "asset": asset,
                "allowTrade": evidence_pack["step_6"]["allowTrade"],
                "evidence": evidence_pack
            }

        except Exception as e:
            print(f"[ORCHESTRATOR] Critical Failure in Blueprint Cycle: {e}")
            import traceback
            traceback.print_exc()
            return {"status": "ERROR", "error": str(e), "audit_id": self.audit_id}
