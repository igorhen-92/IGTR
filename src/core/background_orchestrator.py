import os
import json

KNOWLEDGE_PATH = "src/core/knowledge_base.json"
ASSETS = ["ABEV3", "B3SA3", "BBAS3", "BBDC3", "BBDC4", "BBSE3", "BPAC11", "BRAP4", "BRFS3", "BRKM5", "CCRO3", "CEAB3", "CMIG4", "CPFE3", "CPLE6", "CSAN3", "CSNA3", "CYRE3", "EGIE3", "ELET3", "ELET6", "EMBR3", "ENGI11", "EQTL3", "EZTC3", "FLRY3", "GGBR4", "GOAU4", "HAPV3", "HYPE3", "IGTI11", "IRBR3", "JBSS3", "KLBN11", "LREN3", "MGLU3", "PETR4", "RENT3", "VALE3", "WEGE3", "YDUQ3"]
TIMEFRAMES = ["5m", "15m", "30m", "1h", "1D"]

class BackgroundOrchestrator:
    """Block 5: Sovereignty AI that detects gaps and commands the execution engine."""
    def __init__(self):
        self.knowledge = {}
        if os.path.exists(KNOWLEDGE_PATH):
            with open(KNOWLEDGE_PATH, "r") as f:
                self.knowledge = json.load(f)

    def select_next_target(self):
        # STRATEGIC ALLOCATION V2
        # maps tests, approvals, and score for every cluster
        coverage = {a: {t: {"tests": 0, "approvals": 0, "score": 0.0} for t in TIMEFRAMES} for a in ASSETS}
        
        for h, data in self.knowledge.items():
            a = data.get("asset")
            t = data.get("tf")
            if a in coverage and t in coverage[a]:
                coverage[a][t]["tests"] += 1
                if data.get("approved"):
                    coverage[a][t]["approvals"] += 1
                    coverage[a][t]["score"] += data.get("score", 0.0)
                
        human_rejections = {a: {t: 0 for t in TIMEFRAMES} for a in ASSETS}
        ledger_path = "src/dashboard/data/real_world_interactions_ledger.json"
        try:
            if os.path.exists(ledger_path):
                with open(ledger_path, "r") as f:
                    ledg = json.load(f)
                    for l in ledg:
                        if l.get("action") in ["IGNORED", "REJECTED"]:
                            la, lt = l.get("asset"), l.get("tf")
                            if la in human_rejections and lt in human_rejections[la]:
                                human_rejections[la][lt] += 1
        except: pass
                
        highest_priority = -999999
        target_asset = ASSETS[0]
        target_tf = TIMEFRAMES[0]
        rationale = ""
        
        for a in ASSETS:
            for t in TIMEFRAMES:
                stats = coverage[a][t]
                tests = stats["tests"]
                approvals = stats["approvals"]
                
                # Priority math: 
                # 1. High priority for completely unexplored (Exploration)
                # 2. High priority for high approval rates (Exploitation of fertile ground)
                # 3. Massive penalty if tests > 10 and 0 approvals (Barren Quarantine)
                
                if tests == 0:
                    priority = 1000  # Pure exploration
                    rat = f"Exploração Primitiva (0 testes no cluster {a}-{t})."
                else:
                    success_rate = approvals / tests
                    
                    # 7.5 ML Reinforcement Layer
                    human_ign = human_rejections[a][t]
                    human_penalty = -500 if human_ign > 5 else 0
                    quarantine_penalty = -500 if (tests > 15 and approvals == 0) else human_penalty
                    
                    if quarantine_penalty < 0:
                        try:
                            msg = "Cluster morto (0% SR)" if human_penalty == 0 else f"Taxa Extrema Override Manual/Ignorado ({human_ign}x)"
                            from src.core.operational_logger import OperationalLogger
                            OperationalLogger.log_event("QUARANTINE", "Background Orchestrator", f"{a}-{t}", f"{msg}. Forçando desvio.", "WARNING")
                        except: pass
                    
                    priority = (success_rate * 50) - (tests * 2) + quarantine_penalty
                    rat = f"Alocação Estratégica (Taxa de Sucesso: {round(success_rate*100,1)}%, Testes: {tests})."
                    
                if priority > highest_priority:
                    highest_priority = priority
                    target_asset = a
                    target_tf = t
                    rationale = rat
                    
        print(f"\n🎯 [ORCHESTRATOR V2] Inteligência Estratégica de Foco:")
        print(f"   => ALVO PRIORITÁRIO: {target_asset} em {target_tf} (Score Prio: {round(highest_priority,1)})")
        print(f"   => Racionalógico: {rationale}")
        
        # 4.3 and 4.4 Materialization
        asset_states = {}
        non_trade_ranks = []
        for a in ASSETS:
            for t in TIMEFRAMES:
                stats = coverage[a][t]
                sr = stats["approvals"] / max(1, stats["tests"])
                penalty = -500 if (stats["tests"] > 15 and stats["approvals"] == 0) else 0
                state = "QUARANTINED" if penalty < 0 else "EXPLORABLE"
                if a not in asset_states: asset_states[a] = {}
                asset_states[a][t] = {"status": state, "tests": stats["tests"], "SR": round(sr, 2)}
                if state == "QUARANTINED":
                    non_trade_ranks.append({"asset": a, "tf": t, "tests_failed": stats["tests"]})
        
        os.makedirs("src/dashboard/data", exist_ok=True)
        with open("src/dashboard/data/asset_states.json", "w") as f:
            json.dump(asset_states, f, indent=4)
        
        non_trade_ranks = sorted(non_trade_ranks, key=lambda x: x["tests_failed"], reverse=True)
        with open("src/dashboard/data/non_trade_rankings.json", "w") as f:
            json.dump(non_trade_ranks, f, indent=4)
        
        return target_asset, target_tf

if __name__ == "__main__":
    orc = BackgroundOrchestrator()
    orc.select_next_target()
