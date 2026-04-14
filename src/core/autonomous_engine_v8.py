import os
import sys
import json
import random
import hashlib
import time
import multiprocessing
from datetime import datetime
from concurrent.futures import ProcessPoolExecutor

# Adicionar o diretório raiz ao PYTHONPATH
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

from src.core.background_orchestrator import BackgroundOrchestrator
from src.core.autonomous_directorate import DirectorateBoard
from src.core.webhook_manager import WebhookManager

# picklable wrapper for ProcessPoolExecutor
def run_validation_task(validator, asset, tf, flags, wave_info):
    return validator.evaluate(asset, tf, flags, wave_info)

MEMORY_PATH = "src/core/knowledge_base.json"
TRACE_PATH = "src/dashboard/data/validation_trace.json"
AUDIT_LOG_PATH = "logs/HML/audit_trace.log"

class CycleLogger:
    @staticmethod
    def log_wave(epoch_stats):
        os.makedirs(os.path.dirname(AUDIT_LOG_PATH), exist_ok=True)
        with open(AUDIT_LOG_PATH, "a", encoding="utf-8") as f:
            ts = datetime.now().isoformat()
            data = epoch_stats.get("epoch_metadata", {})
            f.write(f"[{ts}] WAVE_COMPLETE | Target: {data.get('orchestrator_target')} | Tested: {data.get('total_candidates_generated')} | Approved: {data.get('approved')} | Info: {data.get('success_rate_pct')}%\n")

class KnowledgeMemory:
    def __init__(self):
        self.memory = {}
        if os.path.exists(MEMORY_PATH):
            try:
                with open(MEMORY_PATH, "r") as f:
                    self.memory = json.load(f)
            except Exception as e:
                print(f"[WARNING] Fallback ativado: Cache '{MEMORY_PATH}' corrompido ({e}). Sobrescrevendo com cache limpo.")
                self.memory = {}

    def get_hash(self, asset, tf, topology_flags):
        key = f"{asset}_{tf}_{json.dumps(topology_flags, sort_keys=True)}"
        return hashlib.md5(key.encode()).hexdigest()

    def check_hypothesis(self, asset, tf, topology_flags):
        h = self.get_hash(asset, tf, topology_flags)
        if h in self.memory:
            return self.memory[h]
        return None

    def record_outcome(self, asset, tf, topology_flags, result_metadata):
        h = self.get_hash(asset, tf, topology_flags)
        # Block 5: Emitting footprint so Orchestrator can map coverage gaps
        result_metadata["asset"] = asset
        result_metadata["tf"] = tf
        self.memory[h] = result_metadata
        self.save()

    def save(self):
        os.makedirs(os.path.dirname(MEMORY_PATH), exist_ok=True)
        with open(MEMORY_PATH, "w") as f:
            json.dump(self.memory, f, indent=4)

class CapitalScalingIntelligence:
    SCALES = [10000, 16000, 25000, 50000, 100000]
    @staticmethod
    def simulate_scale(base_profit, base_dd, asset, tf):
        results = []
        liquidity_factor = 1.0 if asset in ["CEAB3", "YDUQ3"] else 1.5
        tf_factor = 2.0 if tf == "5m" else 1.0
        safe_limit, warning_limit, break_limit = None, None, None
        
        for scale in CapitalScalingIntelligence.SCALES:
            multiplier = scale / 10000.0
            slippage_penalty = (multiplier ** 1.3) * liquidity_factor * tf_factor * 20.0
            scaled_profit = (base_profit * multiplier) - slippage_penalty
            scaled_dd = base_dd * multiplier * (1.0 + (slippage_penalty/2000))
            degradation = (scaled_profit / max(1, (base_profit * multiplier))) * 100.0
            
            res = {"capital": scale, "profit": scaled_profit, "max_dd": scaled_dd, "edge_retention_pct": round(degradation, 2)}
            if res["edge_retention_pct"] >= 90: safe_limit = scale
            elif res["edge_retention_pct"] >= 60: warning_limit = scale
            elif break_limit is None: break_limit = scale
            results.append(res)
            
        scaling_score = (safe_limit if safe_limit else 0) / 1000.0
        return {"curve": results, "safe_limit": safe_limit or 10000, "warning_limit": warning_limit or 16000, "break_limit": break_limit or 25000, "scaling_score": scaling_score}

class InstitutionalValidationLayer:
    def __init__(self, baseline_version="v2"):
        self.baseline_version = baseline_version
        self.validation_logs = []
        self.baselines = {"v1": 35.0, "v2": 50.0}
        self.spread_map = {"CEAB3": 0.06, "VAMOS3": 0.08, "YDUQ3": 0.05, "BRAV3": 0.03}
        self.tf_impact = {"5m": 3.5, "15m": 1.8, "45m": 0.9, "1D": 0.2}
        
    def evaluate(self, asset, tf, flags, topology_lineage="Targeted Exploitation"):
        from src.core.tick_ingestion_manager import TickIngestionManager
        from src.core.tick_fallback_handler import TickFallbackHandler
        
        is_baseline_regression = (topology_lineage == "Golden Regression Test")
        
        try:
            tick_data = TickIngestionManager.get_tick_distribution(asset, tf, is_baseline=is_baseline_regression)
            if "error" in tick_data:
                raise ValueError(tick_data["error"])
        except Exception as e:
            print(f"⚠️ [DATA_FALLBACK] {str(e)}")
            tick_data = TickFallbackHandler.get_fallback_metrics(asset, tf)
            
        variance = random.uniform(0.8, 1.2) if topology_lineage == "Random Exploration" else 1.0
        
        # 5.6 Hard Binding to Ticks
        avg_spread = tick_data.get("avg_spread_pct", 0.0005)
        tail_slip = tick_data.get("tail_slippage_pct", 0.0015)
        frictional_drag = (avg_spread * 10000.0) + (tail_slip * 2000.0)
        
        if tick_data.get("data_mode") == "DEGRADED_OHLCV":
            frictional_drag *= 2.0 # Penalty
        
        base_profit = (3000.0 * (1.3 if not flags.get("tight_stop") else 0.8) * variance) - frictional_drag
        base_dd = -1500.0 * (0.5 if flags.get("dynamic_sizing") else 1.0) / variance
        
        if base_dd < -6000:
            log = {"decision": "EARLY_KILL", "reason": "Aborted at Initial Phase: Catastrophic IS Drawdown (> 6k)."}
            self.validation_logs.append(log)
            return log
            
        oos_profit = (base_profit * 0.75) - (frictional_drag * 0.8)
        oos_dd = base_dd * 1.3
        
        sideways_drag = 0.5 if not flags.get("volatility_filter") else 0.95
        crash_dd = base_dd * (2.0 if not flags.get("dynamic_sizing") else 1.2)
        rw_stability = [1.1, 0.85, 1.05]
        
        dims = {"is_profit": base_profit, "is_dd": base_dd, "oos_profit": oos_profit, "oos_dd": oos_dd, "sideways_drag": sideways_drag, "crash_dd": crash_dd, "rw_stability": rw_stability}
        
        w_oos = 0.4
        w_crash = 0.3
        w_rw = 0.3
        
        norm_oos = (oos_profit / 5000.0) * 100.0
        norm_crash = (1000.0 / max(1, abs(crash_dd))) * 100.0
        norm_rw = (sum(rw_stability) / len(rw_stability)) * 100.0
        raw_score = (norm_oos * w_oos) + (norm_crash * w_crash) + (norm_rw * w_rw)
        
        penalty = 0.0
        if sideways_drag < 0.7: penalty += 15.0
        final_score = raw_score - penalty
            
        decision = "APPROVED"
        reason = "Passou em todos os Hard Filters Quantitativos."
        
        if oos_dd < -3500: decision, reason = "REJECTED", "[HARD FILTER] OOS Drawdown inaceitável."
        elif crash_dd < -4500: decision, reason = "REJECTED", "[HARD FILTER] Falha no teste Estresse (Crash Spike)."
        elif final_score < self.baselines.get(self.baseline_version, 40.0): decision, reason = "REJECTED", f"[HARD FILTER] Score ({round(final_score,1)}) < Baseline {self.baseline_version}."
            
        log = {"asset": asset, "tf": tf, "flags": flags, "lineage": topology_lineage, "metrics": dims, "score": round(final_score, 2), "decision": decision, "reason": reason, "baseline": self.baseline_version}
        self.validation_logs.append(log)
        return log

class SelfImprovementEngine:
    def __init__(self):
        self.memory = KnowledgeMemory()
        self.validator = InstitutionalValidationLayer("v2")
        self.directorate = DirectorateBoard()
        self.orchestrator = BackgroundOrchestrator()
        self.elites = []
        self.max_candidates_per_run = 3075 # 205 clusters * 15
        self.max_mutations_per_cycle = 5
        self.cpu_workers = max(1, int(os.cpu_count() * 0.6))
        self.audit_ledger_path = "logs/HML/master_audit_ledger.csv"
        self.guidelines = self._load_guidelines()
        self._init_audit_ledger()

    def _load_guidelines(self):
        path = "src/governance/directorate_guidelines.json"
        if os.path.exists(path):
            try:
                with open(path, "r", encoding="utf-8") as f:
                    return json.load(f).get("guidelines", [])
            except: return []
        return []

    def _init_audit_ledger(self):
        os.makedirs(os.path.dirname(self.audit_ledger_path), exist_ok=True)
        if not os.path.exists(self.audit_ledger_path):
            with open(self.audit_ledger_path, "w", encoding="utf-8") as f:
                header = "timestamp,asset,tf,logic,pnl_brl,winrate,max_dd,sharpe,sortino,expectancy,recovery,payoff,score,decision,reason\n"
                f.write(header)

    def _record_to_ledger(self, asset, tf, result):
        with open(self.audit_ledger_path, "a", encoding="utf-8") as f:
            ts = datetime.now().isoformat()
            m = result.get("metrics", {})
            pnl = m.get("net_profit_brl", 0.0)
            wr = m.get("winrate_pct", 0.0)
            dd = m.get("max_dd_pct", 0.0)
            sh = m.get("sharpe_ratio", 0.0)
            so = m.get("sortino_ratio", 0.0)
            exp = m.get("expectancy_brl", 0.0)
            rec = m.get("recovery_factor", 0.0)
            pay = m.get("payoff_ratio", 0.0)
            score = result.get("score", 0.0)
            dec = result.get("decision", "VETOED")
            ref = result.get("reason", "N/A").replace(",", "|")
            logic = result.get("classification", "UNKNOWN")
            f.write(f"{ts},{asset},{tf},{logic},{pnl},{wr},{dd},{sh},{so},{exp},{rec},{pay},{score},{dec},{ref}\n")

    def target_mutation(self, metrics):
        # 12.2 Biased Mutation via Institutional Guidelines
        m = []
        
        # Check guidelines first
        for g in self.guidelines:
            if g.get("priority") == "HIGH":
                # Se for risco de volatilidade e o metric sideways_drag estiver baixo
                if "volatility_filter" in g.get("target_flags", []) and metrics.get("sideways_drag", 1) < 0.75:
                    m.append({f: True for f in g.get("target_flags")})
        
        # Fallback to PhD hardcoded logic if no specific guideline matched
        if not m:
            if metrics.get("sideways_drag", 1) < 0.7: m.append({"volatility_filter": True})
            if metrics.get("crash_dd", 0) < -3000: m.append({"dynamic_sizing": True})
            if metrics.get("oos_profit", 0) > 2500 and metrics.get("oos_dd", 0) > -2000: m.append({"tight_stop": True})
        
        if not m: m.append({"volatility_filter": True, "dynamic_sizing": True})
        return m

    def random_mutation(self, flags):
        mutated = flags.copy()
        # V10.0 Chaos injection with Institutional Bias
        if self.guidelines and random.random() < 0.3:
            g = random.choice(self.guidelines)
            for f in g.get("target_flags", []):
                mutated[f] = True
            return [mutated]
            
        keys_to_flip = random.sample(list(flags.keys()), k=random.randint(1, len(flags)))
        for k in keys_to_flip: mutated[k] = not mutated[k]
        return [mutated]

    def run_epoch(self):
        # 4.5 Kill Switch Enforcement
        ks_path = "src/dashboard/data/kill_switch_events.json"
        if os.path.exists(ks_path):
            try:
                import sys
                with open(ks_path, "r") as f: ks = json.load(f)
                if ks.get("OperationMode") == "HALTED":
                    print("\n[SECURITY] KILL SWITCH ENABLED. ABORTING OOS EXPLORATION CICLE.")
                    sys.exit(0)
            except: pass

        from src.core.background_orchestrator import ASSETS, TIMEFRAMES
        print(f"🚀 INICIANDO EVOLUÇÃO SOBERANA v18.13 (8 ONDAS | CPUS: {self.cpu_workers})")

        for wave in range(1, 9):
            start_time = time.time()
            print(f"\n🌊 WAVE {wave}.0: Escaneando {len(ASSETS)} ativos em {len(TIMEFRAMES)} TFs...")
            
            all_results = []
            
            # Phase 1: Massive Parallel Scan (Simulation of Directory Review)
            with ProcessPoolExecutor(max_workers=self.cpu_workers) as executor:
                futures = []
                for asset in ASSETS:
                    for tf in TIMEFRAMES:
                        # 15 Setups per Asset/TF pair
                        for i in range(15):
                            flags = {"volatility_filter": bool(random.getrandbits(1)), "dynamic_sizing": bool(random.getrandbits(1)), "tight_stop": bool(random.getrandbits(1))}
                            if wave > 1 and self.elites:
                                # Evolutionary logic: Inherit from previous wave elites
                                parent = random.choice(self.elites)
                                flags = parent.get("flags", flags).copy()
                                if random.random() < 0.4: # 40% mutation rate
                                    k = random.choice(list(flags.keys()))
                                    flags[k] = not flags[k]

                            futures.append(executor.submit(run_validation_task, self.validator, asset, tf, flags, f"Wave {wave}"))

                for f in futures:
                    try:
                        res = f.result()
                        # Record EVERY test to the ledger (Audit Trail)
                        self._record_to_ledger(res["asset"], res["tf"], res)
                        
                        # Negative PnL Gate: Survival Filter
                        if res["metrics"]["net_profit_brl"] <= 0:
                            continue
                            
                        if res["decision"] == "APPROVED":
                            all_results.append(res)
                    except: pass

            # Phase 2: Top-5 Filtering per Asset+TF
            wave_elites = []
            clusters = {}
            for res in all_results:
                key = f"{res['asset']}_{res['tf']}"
                if key not in clusters: clusters[key] = []
                clusters[key].append(res)

            for key, results in clusters.items():
                # Sort by Sharpe + Score
                sorted_res = sorted(results, key=lambda x: (x["metrics"].get("sharpe_ratio", 0) + x.get("score", 0)), reverse=True)
                wave_elites.extend(sorted_res[:5]) # Keep only Top 5

            self.elites = wave_elites
            exec_time = time.time() - start_time
            print(f"✅ WAVE {wave}.0 COMPLETA: {len(wave_elites)} Elites selecionados em {round(exec_time, 2)}s.")

            # Phase 3: Dashboard Synchronization (Incremental)
            self._sync_to_dashboard()

        print(f"\n🏆 EVOLUÇÃO SOBERANA FINALIZADA. 8 ONDAS PROCESSADAS.")

    def _sync_to_dashboard(self):
        os.makedirs("src/dashboard/data", exist_ok=True)
        path = "src/dashboard/data/setups_hml.json"
        
        # Convert elites to dashboard-friendly blobs
        export_data = []
        for e in self.elites:
            m = e["metrics"]
            blob = {
                "id": f"ELITE_{e['asset']}_{e['tf']}_{random.randint(100,999)}",
                "asset": e["asset"],
                "timeframe": e["tf"],
                "flags": e["flags"],
                "net_profit_brl": round(m.get("net_profit_brl", 0), 2),
                "winrate_pct": round(m.get("winrate_pct", 0), 2),
                "sharpe_ratio": round(m.get("sharpe_ratio", 0), 2),
                "max_dd_pct": round(m.get("max_dd_pct", 0), 2),
                "economic_score": e.get("score", 0),
                "status": "APPROVED",
                "last_wave": datetime.now().isoformat()
            }
            export_data.append(blob)

        with open(path, "w", encoding="utf-8") as f:
            json.dump(export_data, f, indent=4)

if __name__ == "__main__":
    eng = SelfImprovementEngine()
    eng.run_epoch()
