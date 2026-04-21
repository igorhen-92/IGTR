import pandas as pd
from datetime import datetime
import uuid
import time
from typing import Dict, Any, List

# ----- NOVOS VCORE IMPORTS INSTITUCIONAIS -----
from src.core.vcore.adaptador_mercado_pro import AdaptadorMercadoPro, ProxyPack
from src.core.vcore.perfil_estrategia_pro import PerfilEstrategiaPro
from src.core.vcore.sinais_pro import SinaisPro
from src.core.vcore.macro_contexto_pro import MacroContextoPro
from src.core.vcore.contexto_grupo_pro import ContextoGrupoPro
from src.core.vcore.contexto_pro import ContextoPro
from src.core.vcore.qualidade_pro import QualidadePro
from src.core.vcore.avaliacao_pro import AvaliacaoPro, DecisionClass
from src.core.vcore.politica_risco_pro import PoliticaRiscoPro
from src.core.vcore.politica_parametros_pro import PoliticaParametrosPro
from src.core.vcore.execucao_pro import ExecucaoPro, TradeState
from src.core.vcore.saidas_pro import SaidasPro
from src.core.vcore.registros_pro import RegistrosPro, LegacyPayloadModel

class UniversalBlueprintOrchestrator:
    """
    IGTR Universal Orchestrator (V-Core Native V3.0)
    Garante execução transversal do Pipeline Universal estrito.
    """
    def __init__(self, audit_id: str = None):
        self.audit_id = audit_id or f"AUDIT-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:8].upper()}"
        self.version = "3.0.0-GOLD-VCORE"

    def run_full_blueprint_cycle(self, 
                                 asset: str, 
                                 setup_id: str, 
                                 market_data_df: pd.DataFrame,
                                 portfolio_snapshot: Dict[str, Any],
                                 risk_limits: Dict[str, Any],
                                 setup_parameters: Dict[str, Any] = None,
                                 simulated_time_str: str = "") -> Dict[str, Any]:
        """
        Executa sequencia vitalícia V-Core. Gera Trade Real e entrega Evidence Pack JSON V2.
        """
        print(f"[ORCHESTRATOR-VCORE] B3 Engine Initiated: {self.audit_id} | Asset: {asset}")
        
        try:
            # === PASSO 1: A FUNDAÇÃO ===
            mercado = AdaptadorMercadoPro(market_id="B3", asset_class="EQUITY")
            market_profile = mercado.build_market_profile(asset)
            
            perfil = PerfilEstrategiaPro(project_id="IGTR_SWING_B3") # Ou lido do banco DB via setup_id
            doctrine = perfil.fetch_doctrine(strategy_profile_id=setup_id)
            
            # === PASSO 2: OBSERVAÇÃO & GATILHOS ===
            # CHAMADA VETORIZADA V2 (SEM FOR LOOPS OU DICT MOCKS)
            sinais_lib = SinaisPro(doctrine_profile=doctrine)
            opportunities = sinais_lib.scan_opportunities_vectorized(market_data_df, params=setup_parameters)
            
            if not opportunities:
                return {"status": "NO_SIGNAL", "audit_id": self.audit_id}
                
            active_signal = opportunities[0]
            
            # Contextos (Macro, Grupo, Local)
            macro_lib = MacroContextoPro(proxy_pack=market_profile["macroProxyPack"])
            macro_state = macro_lib.evaluate_macro_environment(active_signal.price_plan.is_long)
            
            grupo_lib = ContextoGrupoPro(sector_id="DEFAULT_CLUSTER")
            grupo_state = grupo_lib.evaluate_sector_flow()
            
            # Converte as tail bars para dict apenas nas libs legadas (Serão vetorizadas no futuro)
            bars = market_data_df.tail(10).to_dict('records') if not market_data_df.empty else [{"close": 10.0}]
            local_lib = ContextoPro(asset_symbol=asset)
            local_state = local_lib.build_local_environment(bars)
            
            # === PASSO 3: JULGAMENTO & RISCO ===
            qualidade_lib = QualidadePro()
            quality = qualidade_lib.calculate_integrated_quality(
                signal_quality=active_signal.quality.base_score,
                macro_state=macro_state.overall_state.name,
                group_state=grupo_state.sector_momentum.name,
                local_fragility=local_state.fragility_state
            )
            
            avaliador_lib = AvaliacaoPro(doctrine_validation_bias=doctrine.validation_bias)
            verdict = avaliador_lib.render_verdict(quality)
            
            if not verdict.allow_trade:
                return {"status": "REJECTED_BY_AVALIACAO", "audit_id": self.audit_id, "reasons": verdict.reject_reason_pack}
                
            # Dinheiro Alocado: Politica de Risco Fixa
            risco_lib = PoliticaRiscoPro(max_capital_per_product=risk_limits.get("max_exposure", 20000.0))
            asset_price = active_signal.price_plan.entry_trigger
            # Distancia provisória (estimada crua pra calcular size do risco ATR, nao o stop real)
            prov_stop_dist = abs(active_signal.price_plan.stop_loss_trigger - asset_price) / (asset_price if asset_price > 0 else 1)
            budget = risco_lib.compute_size_allocation(verdict, asset_price, prov_stop_dist)
            
            if budget.position_size_shares <= 0:
                 return {"status": "REJECTED_ZERO_SIZE", "audit_id": self.audit_id, "msg": "Risco/Cap alocou 0 shares."}
                 
            # === PASSO 4: MÁQUINA DE ESTADO & GEOMETRIA DE PREÇO ===
            params_lib = PoliticaParametrosPro(atr_period=14)
            fake_atr = asset_price * 0.02 # Simulated ATR
            geometric_params = params_lib.design_parameters(asset_price, fake_atr, active_signal.price_plan.is_long, verdict, local_state)
            
            # --- OVERRIDE SAIDASPRO DINÂMICO (V-CORE) ---
            target_stop = geometric_params.stop_nominal
            target_tp1 = geometric_params.tp1_nominal
            target_tp2 = geometric_params.tp2_nominal
            
            saidas_lib = SaidasPro()
            if setup_parameters and "atr_stop_mult" in setup_parameters:
                # LLM Trailing logic hook overrides fixed percent
                target_stop = saidas_lib.calculate_monotonic_trail(target_stop, asset_price, fake_atr, active_signal.price_plan.is_long)
                
            execucao_lib = ExecucaoPro()
            trade_obj = execucao_lib.register_new_trade(
                trade_id=self.audit_id,
                entry=asset_price,
                qty=budget.position_size_shares,
                stop=target_stop,
                target=target_tp2
            )
            
            # Monotonic Security Guard Test
            trade_obj = execucao_lib.enforce_monotonic_stop(self.audit_id, target_stop, active_signal.price_plan.is_long)
            
            # === FINAL PAYLOAD CREATION ===
            registros_lib = RegistrosPro()
            
            leg_name = f"{asset}|{datetime.now().strftime('%Y%m%d')}|L1"
            
            # Convert internal models natively to Legacy V1 Alerta Trader Format
            telemetry_model = LegacyPayloadModel(
                msg_telegram=f"TRADE APPROVED {asset} @ {asset_price} (Size: {budget.position_size_shares})",
                evento="NOVA_ENTRADA",
                acao="COMPRAR" if active_signal.price_plan.is_long else "VENDER",
                tipo="AÇÃO",
                metodo=setup_id,
                continuacao=False,
                ativo=asset,
                exchange="B3",
                tf="D",
                preco=asset_price,
                tp1=geometric_params.tp1_nominal,
                tp2=geometric_params.tp2_nominal,
                qtdtp1=int(budget.position_size_shares * 0.6), # Parcial de 60%
                qtdtp2=int(budget.position_size_shares * 0.4),
                stop=geometric_params.stop_nominal,
                quantidade=budget.position_size_shares,
                codigo=leg_name,
                tradeId=leg_name,
                tradeIdPrev=leg_name,
                legId=leg_name,
                legSeq=1,
                legIdPrev=leg_name,
                parcialLeg="",
                hora_envio_br=simulated_time_str if simulated_time_str else datetime.now().strftime('%H-%M-%S'),
                rr=1.5,
                status="OK",
                versao=self.version,
                trendState=local_state.regime.name,
                atrRegime="",
                janela="",
                posSideBefore="FLAT",
                metodo_tag=setup_id,
                score=quality.adjusted_score,
                marketRegime=macro_state.overall_state.name,
                contextMult=grupo_state.sector_momentum.name,
                dayKey=int(datetime.now().strftime('%Y%m%d')),
                opSeq=1,
                opId=leg_name,
                motivoExec="ENTRY_SCANNED"
            )
            
            evidence = registros_lib.seal_transaction_v2(telemetry_model)

            print(f"[ORCHESTRATOR-VCORE] Cycle Complete and Audited: {self.audit_id}")
            return {
                "status": "SUCCESS",
                "audit_id": self.audit_id,
                "asset": asset,
                "allowTrade": verdict.allow_trade,
                "decisionClass": verdict.decision_class.name,
                "payloadJSON": evidence.payload_rendered
            }

        except Exception as e:
            print(f"[ORCHESTRATOR-VCORE] Critical Failure in Blueprint Cycle: {e}")
            import traceback
            traceback.print_exc()
            return {"status": "ERROR", "error": str(e), "audit_id": self.audit_id}
