import time
import os
import json
import statistics

class AgentAlpha:
    """Focus: Structural Edge, Dependency on Regimes, and Consistency."""
    def evaluate(self, metrics, flags):
        oos_profit = metrics.get("oos_profit", 0)
        sideways_drag = metrics.get("sideways_drag", 1.0)
        rw_stability = metrics.get("rw_stability", [1.0])
        
        avg_rw = sum(rw_stability) / len(rw_stability)
        rw_std = statistics.stdev(rw_stability) if len(rw_stability) > 1 else 0.0
        
        score = 0.0
        reasons = []
        flags_out = []
        
        if sideways_drag > 0.8:
            score += 0.4
            reasons.append("Forte resiliência em regime lateral.")
            flags_out.append("REGIME_INDEPENDENT")
        else:
            score += 0.1
            reasons.append("Alta dependência de tendência (drag lateral).")
            flags_out.append("TREND_DEPENDENT")
            
        if oos_profit > 2000:
            score += 0.4
            reasons.append("Alpha Out-Of-Sample validado com margem.")
            flags_out.append("OOS_ALPHA_STRONG")
        else:
            score += 0.1
            reasons.append("Edge Out-Of-Sample marginal.")
            flags_out.append("OOS_ALPHA_WEAK")
            
        if avg_rw > 1.0:
            score += 0.2
            reasons.append("Edge consistente em Múltiplas Janelas Temporais.")
            flags_out.append("ROLLING_WINDOW_STABLE")
            
        if rw_std > 0.2:
            score -= 0.3
            reasons.append("Edge Frágil (Alta variância estrutural entre janelas).")
            flags_out.append("FRAGILE_EDGE_VARIANCE")

        score = round(max(0.0, min(1.0, score)), 2)
        return {
            "score": score,
            "flags": flags_out,
            "rationale": " ".join(reasons),
            "recommendation": "APROVAR" if score >= 0.7 else "ACESSO_RESTRITO_OU_REJEITAR"
        }

class AgentRisk:
    """Focus: Systemic Risk, Tail Risk, Volatility."""
    def evaluate(self, metrics, flags):
        crash_dd = metrics.get("crash_dd", 0)
        oos_dd = metrics.get("oos_dd", 0)
        
        score = 0.0
        reasons = []
        flags_out = []
        veto = False
        
        if crash_dd < -4000:
            score = 1.0 # High risk
            reasons.append("Risco Sistêmico Extremo detectado em Fallback Spikes.")
            flags_out.append("CRITICAL_TAIL_RISK")
            veto = True
        elif crash_dd < -2500:
            score += 0.5
            reasons.append("Drawdown de Crash elevado, exigindo scaling conservador.")
            flags_out.append("ELEVATED_TAIL_RISK")
        else:
            score += 0.1
            reasons.append("Proteção ativa contra Tail Risks Institucionais.")
            flags_out.append("TAIL_RISK_PROTECTED")
            
        if oos_dd < -2500 and not veto:
            score += 0.4
            reasons.append("Volatilidade cega (OOS) consumidora de margem excessiva.")
            flags_out.append("HIGH_OOS_VOLATILITY")
            
        oos_profit = metrics.get("oos_profit", 1)
        sharpe_proxy = oos_profit / max(1, abs(oos_dd))
        
        if sharpe_proxy < 0.5 and not veto:
            score += 0.5
            reasons.append("Falso Negativo evitado: Risco totalmente desproporcional ao Retorno (Sharpe < 0.5).")
            flags_out.append("POOR_RISK_REWARD")
            veto = True

        score = round(min(1.0, score), 2)
        return {
            "score": score, # Note: this is a RISK score (higher is worse)
            "flags": flags_out,
            "rationale": " ".join(reasons),
            "veto": veto,
            "recommendation": "VETAR" if veto else "ACEITE_CONDICIONAL" if score > 0.6 else "APROVAR"
        }

class DirectorateBoard:
    def __init__(self):
        self.agent_alpha = AgentAlpha()
        self.agent_risk = AgentRisk()
        self.decisions_log = []
        self.trace_path = "src/dashboard/data/directorate_decisions.json"
        
    def evaluate_setup(self, genotype_id, metrics, flags):
        alpha_report = self.agent_alpha.evaluate(metrics, flags)
        risk_report = self.agent_risk.evaluate(metrics, flags)
        
        final_veto = risk_report["veto"]
        
        # Final qualitative adjustment scalar (modifies Quant Eco Score)
        # E.g. Alpha 0.8, Risk 0.2 -> Modifier 0.6
        qualitative_modifier = alpha_report["score"] - risk_report["score"]
        
        board_decision = {
            "genotype_id": genotype_id,
            "timestamp": time.time(),
            "agent_alpha": alpha_report,
            "agent_risk": risk_report,
            "final_verdict": {
                "vetoed": final_veto,
                "qualitative_modifier": round(qualitative_modifier, 2),
                "consensus": "VETO INSTITUCIONAL" if final_veto else "APROVADO POR CONSENSO" if qualitative_modifier > 0 else "APROVAÇÃO COM RESSALVAS"
            }
        }
        
        if final_veto:
            from src.core.operational_logger import OperationalLogger
            OperationalLogger.log_event("VETO", "Autonomous Directorate", genotype_id, risk_report["rationale"], "CRITICAL")
        
        self.decisions_log.append(board_decision)
        return board_decision

    def export_decisions(self):
        os.makedirs(os.path.dirname(self.trace_path), exist_ok=True)
        
        existing = []
        if os.path.exists(self.trace_path):
            try:
                with open(self.trace_path, "r", encoding="utf-8") as f:
                    existing = json.load(f)
            except: pass
            
        existing.extend(self.decisions_log)
        
        with open(self.trace_path, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=4)
