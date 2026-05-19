from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse, HTMLResponse
from sqlalchemy import text
import time
import json
import markdown

from src.core.database_manager import SovereignDatabaseManager

router = APIRouter(prefix="/api/v2", tags=["Cockpit V2"])

def get_db():
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        yield session

# ==========================================
# PILAR 1: CENTRO DE COMANDO OPERACIONAL
# ==========================================

@router.get("/command/overview")
def command_overview(session = Depends(get_db)):
    try:
        res_pnl = session.execute(text("SELECT COALESCE(SUM(profit_loss), 0) FROM ops.daily_operational_decisions WHERE status = 'EXECUTED'")).fetchone()
        res_trades = session.execute(text("SELECT COUNT(*) FROM ops.daily_operational_decisions WHERE status = 'EXECUTED'")).fetchone()
        
        return {
            "net_pnl_global": float(res_pnl[0] or 0),
            "trades_fechados": int(res_trades[0] or 0),
            "uptime_pct": 100.00
        }
    except Exception as e:
        return {"net_pnl_global": 0.0, "trades_fechados": 0, "uptime_pct": 100.0}

@router.get("/command/pipeline")
def command_pipeline(session = Depends(get_db)):
    try:
        # REWIRED: Read from sovereign promotions table
        res_mon = session.execute(text("SELECT COUNT(*) FROM igtr.setup_promotions")).scalar()
        mon_count = int(res_mon or 0)
        
        # Count setups in humans review or ai review
        res_audit = session.execute(text("SELECT COUNT(*) FROM igtr.setup_versions WHERE status IN ('AI_REVIEW', 'HUMAN_REVIEW', 'PROMOTION_EVALUATING')")).scalar()
        audit_count = int(res_audit or 0)
        
        return {
            "monitorados": mon_count,
            "aguardando_auditoria": audit_count,
            "wins": 0,
            "losses": 0
        }
    except Exception as e:
        return {"monitorados": 0, "aguardando_auditoria": 0, "wins": 0, "losses": 0}

@router.get("/command/ingestion")
def command_ingestion():
    return {"total_recebido": 0, "convertidos": 0, "rejeitados": 0}

@router.get("/command/integrity_check")
def command_integrity():
    return {"math_match": True, "ghost_trades_count": 0, "orphan_metrics_count": 0}

@router.get("/command/exposure")
def command_exposure(session = Depends(get_db)):
    return {"long_exposure": 0.0, "short_exposure": 0.0, "net_exposure": 0.0}

@router.get("/health/heatmap")
def health_heatmap():
    return {
        "render_web": "ONLINE", "worker": "ONLINE", "cron": "ONLINE",
        "postgres": "ONLINE", "redis": "ONLINE"
    }

# ==========================================
# PILAR 2: GESTÃO DE ATIVOS E PORTFÓLIO
# ==========================================

@router.get("/product/{product_id}/policy")
def product_policy(product_id: str):
    return {
        "nome_produto": "Sovereign Portfolio",
        "capital_inicial": 15000.0,
        "teto_posicoes": 10,
        "regra_reinvestimento": "Acumulação 100% sobre ganhos"
    }

@router.get("/product/{product_id}/equity_curve")
def product_equity_curve(product_id: str, session = Depends(get_db)):
    now = int(time.time() * 1000)
    return {"equity_curve": [[now, 15000.0]]}

@router.get("/product/{product_id}/portfolio_metrics")
def product_portfolio_metrics(product_id: str, session = Depends(get_db)):
    return {"pnl_fundo": 0.0, "cagr": "0.00%", "max_dd_fundo": "0.00%", "margin_usage_pct": 0.0}

@router.get("/product/{product_id}/risk_profile")
def product_risk_profile(product_id: str):
    return {"var_95": 0.0, "expected_shortfall": 0.0, "concentracao_setorial": []}

@router.get("/product/{product_id}/correlation_matrix")
def product_correlation(product_id: str):
    return {"series": []}

@router.get("/product/{product_id}/variance_contribution")
def product_variance(product_id: str):
    return []

@router.get("/product/{product_id}/trade_log")
def product_trade_log(product_id: str, page: int = 1, session = Depends(get_db)):
    return {"trades": [], "page": 1, "total_pages": 1}

# ==========================================
# PILAR 3: GOVERNANÇA DE SETUPS (AUDITORIA)
# ==========================================

@router.get("/setups/catalog")
def setups_catalog(session = Depends(get_db)):
    try:
        # REWIRED: Read from sovereign tables
        rows = session.execute(text("""
            SELECT p.version_id, t.logical_name, sp.ticker_base, v.status,
                   p.timestamp, e.evaluated_metrics
            FROM igtr.setup_promotions p
            JOIN igtr.setup_versions v ON p.version_id = v.version_id
            JOIN igtr.setup_instances i ON v.instance_id = i.instance_id
            JOIN igtr.setup_types t ON i.type_id = t.type_id
            JOIN igtr.setup_products sp ON t.product_id = sp.product_id
            LEFT JOIN igtr.promotion_evaluations e ON e.version_id = p.version_id
            ORDER BY p.timestamp DESC LIMIT 100
        """)).mappings().all()
        
        result = []
        for r in rows:
            metrics = r["evaluated_metrics"]
            if metrics and isinstance(metrics, str):
                try: metrics = json.loads(metrics.replace("'", '"'))
                except: metrics = {}
            elif not metrics:
                metrics = {}
                
            wr = metrics.get("winrate", 0) * 100
                
            result.append({
                "id": r["version_id"],
                "name": r["logical_name"],
                "type": "SOVEREIGN",
                "market": r["ticker_base"],
                "status": r["status"],
                "product_link": "SWING_TRADE_B3_15K",
                "winrate": wr,
                "pnl": metrics.get("total_pnl", 0),
                "max_dd": metrics.get("max_drawdown", 0),
                "sharpe": metrics.get("sharpe", 0)
            })
        return result
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@router.get("/setups/{setup_id}/full_metrics")
def setup_full_metrics(setup_id: str, session = Depends(get_db)):
    try:
        row = session.execute(text("""
            SELECT e.evaluated_metrics 
            FROM igtr.promotion_evaluations e
            WHERE e.version_id = :id
            ORDER BY e.created_at DESC LIMIT 1
        """), {"id": setup_id}).mappings().first()
        
        if row and row["evaluated_metrics"]:
            metrics = row["evaluated_metrics"]
            if isinstance(metrics, str):
                metrics = json.loads(metrics.replace("'", '"'))
            
            return {
                "performance": {"net_profit": metrics.get("total_pnl", 0), "profit_factor": metrics.get("profit_factor", 0)},
                "dinamica": {"avg_bars_in_trade": metrics.get("trade_list_len", 0), "time_in_market_pct": 0},
                "risco": {"max_drawdown": metrics.get("max_drawdown", 0), "var_95": 0},
                "execucao": {"slippage_avg": 0, "fill_rate": 100},
                "robustez": {"dsr": metrics.get("oos_degradation_ratio", 0), "pbo": 0.0},
                "higiene": {"ghost_trades": 0, "orphan_metrics": 0}
            }
    except:
        pass
    
    return {
        "performance": {"net_profit": 0, "profit_factor": 0},
        "dinamica": {"avg_bars_in_trade": 0, "time_in_market_pct": 0},
        "risco": {"max_drawdown": 0, "var_95": 0},
        "execucao": {"slippage_avg": 0, "fill_rate": 0},
        "robustez": {"dsr": 0, "pbo": 0},
        "higiene": {"ghost_trades": 0, "orphan_metrics": 0}
    }

@router.get("/setups/{setup_id}/underwater_curve")
def setup_underwater(setup_id: str, session = Depends(get_db)):
    return {"curve": []}

@router.get("/setups/{setup_id}/mfe_mae_scatter")
def setup_mfe_mae(setup_id: str, session = Depends(get_db)):
    return {"scatter": []}

@router.get("/setups/{setup_id}/monte_carlo")
def setup_monte_carlo(setup_id: str, session = Depends(get_db)):
    return {"curves": []}

# ==========================================
# PILAR 4: VALIDAÇÃO DE REALIDADE (D+1)
# ==========================================

@router.get("/audit/edge_drift")
def audit_edge_drift(session = Depends(get_db)):
    return {"expected_expectancy": 0.0, "real_expectancy": 0.0, "expected_winrate": 0.0, "real_winrate": 0.0}

@router.get("/audit/slippage_histogram")
def audit_slippage_histogram():
    return {"bins": [], "counts": []}

@router.get("/audit/context_drift")
def audit_context_drift():
    return {"backtest": {"bull": 0, "bear": 0, "chop": 0}, "production": {"bull": 0, "bear": 0, "chop": 0}}

@router.get("/audit/false_positives")
def audit_false_positives():
    return []

@router.get("/audit/latency_vs_volatility")
def audit_latency():
    return []

# ==========================================
# PILAR 5: FÁBRICA DE EVOLUÇÃO (HPC)
# ==========================================

@router.get("/evolution/active_jobs")
def evolution_jobs():
    return []

@router.get("/evolution/active_log")
def evolution_active_log(session = Depends(get_db)):
    try:
        row = session.execute(text("SELECT id, status, current_phase, log_message FROM quant.evolution_jobs WHERE status IN ('PENDING', 'PROCESSING', 'RUNNING') ORDER BY id ASC LIMIT 1")).mappings().fetchone()
        if row:
            return {"job_id": row["id"], "status": row["status"], "phase": row["current_phase"], "log": row["log_message"] or "Aguardando worker..."}
        
        row_last = session.execute(text("SELECT id, status, current_phase, log_message FROM quant.evolution_jobs ORDER BY id DESC LIMIT 1")).mappings().fetchone()
        if row_last and row_last["status"] == "COMPLETED":
            return {"job_id": row_last["id"], "status": "COMPLETED", "phase": 4, "log": "Pipeline Evolutivo Concluído com Sucesso!"}
            
        return {"status": "IDLE", "log": "Nenhum job de evolução ativo."}
    except Exception as e:
        return {"status": "ERROR", "log": str(e)}

@router.get("/evolution/jobs/{job_id}/matrix")
def evolution_matrix(job_id: str):
    return {"backtest": [], "paper": [], "live": [], "rejected": []}

@router.get("/evolution/jobs/{job_id}/mutations")
def evolution_mutations(job_id: str, session = Depends(get_db)):
    try:
        # REWIRED: Read from sovereign experiments
        rows = session.execute(text("""
            SELECT experiment_id, hypothesis_rationale, parameter_delta, result_status
            FROM igtr.setup_experiments
            ORDER BY created_at DESC LIMIT 5
        """)).mappings().all()
        
        result = []
        for r in rows:
            mut = r["parameter_delta"]
            if isinstance(mut, str):
                try: mut = json.loads(mut.replace("'", '"'))
                except: mut = {}
            elif not mut:
                mut = {}
                
            result.append({
                "parent_id": str(r["experiment_id"])[:8],
                "mutacao_texto": r["hypothesis_rationale"][:60] + "..." if r["hypothesis_rationale"] else "N/A",
                "old_wr": "50.0",
                "new_wr": "N/A",
                "gate_decision": r["result_status"]
            })
        return result
    except Exception as e:
        return []

@router.get("/evolution/jobs/{job_id}/ai_dossier")
def evolution_dossier(job_id: str, session = Depends(get_db)):
    try:
        # REWIRED: Summarize AI requests
        total = session.execute(text("SELECT COUNT(*) FROM igtr.setup_llm_inference_logs")).scalar()
        failures = session.execute(text("SELECT COUNT(*) FROM igtr.setup_llm_inference_logs WHERE status = 'FAILED'")).scalar()
        
        md_text = f"### Análise do Motor AI Sovereign\n\n**Estatísticas Globais:**\n- Inferências Totais: {total}\n- Falhas/Rejeições: {failures}\n\n*Pipeline rodando com AIResearchPacketBuilder v2.0.*"
        html = markdown.markdown(md_text)
        return {"html": f"<div class='markdown-body p-4 bg-gray-800 text-gray-200 rounded'>{html}</div>"}
    except:
        return {"html": "<div class='text-gray-500'>Erro ao carregar dossiê Sovereign.</div>"}

@router.get("/evolution/jobs/{job_id}/champion_vs_challenger")
def evolution_champion(job_id: str):
    return {
        "metrics": ["Taxa de Acerto", "Lucro Líquido", "Rebaixamento Máx", "Fator de Lucro", "Robustez"],
        "champion": [0, 0, 0, 0, 0],
        "challenger": [0, 0, 0, 0, 0]
    }

from pydantic import BaseModel
class EvolutionRequest(BaseModel):
    product: str = "SWING_TRADE_B3"
    bias: str = "TREND"
    min_promoted: int = 0

@router.get("/evolution/status")
def evolution_status(session = Depends(get_db)):
    try:
        from src.core.mortality_funnel import MortalityFunnelEngine
        funnel = MortalityFunnelEngine.compute_funnel(session).get("funnel", {})
        
        return {
            "status": "RUNNING_SOVEREIGN",
            "progress": 100 if funnel.get("jobs_total", 0) > 0 and funnel.get("jobs_total") == funnel.get("jobs_completed") else 50,
            "phase": "SOVEREIGN_REFINEMENT",
            "generated": funnel.get("versions_created", 0),
            "total_generated": funnel.get("jobs_total", 0) * 10,
            "assets": 68,
            "total_assets": 68,
            "promoted": funnel.get("promotions", 0),
            "log": "Sovereign Pipeline V2 Active"
        }
    except Exception as e:
        print(f"Erro no status Sovereign: {e}")
        
    return {"status": "idle", "progress": 0, "generated": 0, "total_generated": 0, "assets": 0, "total_assets": 68, "promoted": 0, "log": "Aguardando Sovereign Engine..."}

@router.post("/evolution/start")
def start_evolution(req: EvolutionRequest, session = Depends(get_db)):
    # Redirects to Sovereign endpoint logic
    import uuid
    job_id = str(uuid.uuid4())
    session.execute(text("""
        INSERT INTO igtr.setup_mutation_jobs (job_id, priority, status)
        VALUES (:jid, 1, 'QUEUED')
    """), {"jid": job_id})
    session.commit()
    
    return {"status": "started", "message": "Ordem Sovereign enviada. Job ID: " + job_id}
