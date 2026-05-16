from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy import text

from src.core.database_manager import SovereignDatabaseManager

router = APIRouter(prefix="/api/v5/sovereign", tags=["Sovereign Evolution"])

def get_db():
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        yield session

@router.get("/evolution/funnel")
def get_mortality_funnel(session = Depends(get_db)):
    from src.core.mortality_funnel import MortalityFunnelEngine
    return MortalityFunnelEngine.compute_funnel(session)

@router.get("/evolution/criteria")
def get_promotion_criteria(session = Depends(get_db)):
    row = session.execute(text("SELECT * FROM igtr.promotion_criteria WHERE is_active = true")).mappings().all()
    return [dict(r) for r in row]

@router.get("/metrics/{version_id}")
def get_version_metrics(version_id: str, session = Depends(get_db)):
    trades_rows = session.execute(text(
        "SELECT * FROM igtr.setup_trades WHERE version_id = :vid"
    ), {"vid": version_id}).mappings().all()
    
    if not trades_rows:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail=f"BLOCKED_MISSING_TRADE_LINEAGE: No trades found in DB for {version_id}")
        
    snapshot_row = session.execute(text(
        "SELECT * FROM igtr.metric_snapshots WHERE setup_version_id = :vid ORDER BY calculated_at DESC LIMIT 1"
    ), {"vid": version_id}).mappings().fetchone()
    
    if not snapshot_row:
        from fastapi import HTTPException
        raise HTTPException(status_code=422, detail=f"BLOCKED_MISSING_METRIC_SNAPSHOT: No metric snapshot found in DB for {version_id}")

    from src.core.metric_matrix import MetricMatrixEngine
    matrix = MetricMatrixEngine.compute_full_matrix([dict(r) for r in trades_rows])
    return matrix

@router.get("/promoted")
def get_promoted_setups(session = Depends(get_db)):
    rows = session.execute(text(
        "SELECT version_id, parameters_jsonb, status FROM igtr.setup_versions WHERE status::text LIKE 'PROMOTED%' OR status::text = 'PROMOTION_QUARANTINED'"
    )).mappings().all()
    
    setups = []
    quarantined = []
    
    for r in rows:
        params = r.get("parameters_jsonb", {})
        if isinstance(params, str):
            import json
            params = json.loads(params)
            
        trade_count_row = session.execute(text(
            "SELECT COUNT(*) as count FROM igtr.setup_trades WHERE version_id = :vid"
        ), {"vid": r["version_id"]}).mappings().fetchone()
        
        trade_count = trade_count_row["count"] if trade_count_row else 0
        
        snapshot_row = None
        try:
            snapshot_row = session.execute(text(
                "SELECT * FROM igtr.metric_snapshots WHERE setup_version_id = :vid ORDER BY calculated_at DESC LIMIT 1"
            ), {"vid": r["version_id"]}).mappings().fetchone()
        except Exception:
            pass
            
        if trade_count == 0 or not snapshot_row:
            # P0: Exterminar fallbacks. Nunca retornar dados fake.
            blocking_reason = "BLOCKED_MISSING_TRADE_LINEAGE" if trade_count == 0 else "BLOCKED_MISSING_METRIC_SNAPSHOT"
            
            # Se for estritamente uma chamada para um único setup ou dashboard exigir bloqueio duro:
            # Em vez de derrubar todo o dashboard com 422, colocamos o setup na lista de quarentena
            # com todas as métricas zeradas, sinalizando o bloqueio na interface.
            setups.append({
                "version_id": r["version_id"],
                "asset": params.get("asset", "UNKNOWN"),
                "family": params.get("family", "UNKNOWN"),
                "regime": params.get("regime", "UNKNOWN"),
                "max_holding_bars": params.get("max_holding_bars", 0),
                "overnight_allowed": params.get("overnight_allowed", False),
                "metrics": {
                    "win_rate": 0,
                    "net_sharpe": 0,
                    "net_sortino": 0,
                    "annual_net_pnl": 0
                },
                "status": "PROMOTION_QUARANTINED",
                "waiver": blocking_reason
            })
        else:
            # Valid setup
            setups.append({
                "version_id": r["version_id"],
                "asset": params.get("asset", "UNKNOWN"),
                "family": params.get("family", "UNKNOWN"),
                "regime": params.get("regime", "UNKNOWN"),
                "max_holding_bars": params.get("max_holding_bars", 0),
                "overnight_allowed": params.get("overnight_allowed", False),
                "metrics": {
                    "win_rate": snapshot_row.get("win_rate", 0),
                    "net_sharpe": snapshot_row.get("net_sharpe", 0),
                    "net_sortino": snapshot_row.get("net_sortino", 0),
                    "annual_net_pnl": snapshot_row.get("annual_net_pnl", 0)
                },
                "status": r["status"],
                "waiver": None
            })
            
    return {"setups": setups}

@router.get("/lineage/{version_id}")
def get_lineage(version_id: str, session = Depends(get_db)):
    rows = session.execute(text("""
        SELECT l.parent_version_id, l.child_version_id, l.generation_depth, l.mutation_reason
        FROM igtr.setup_lineage l
        WHERE l.child_version_id = :vid OR l.parent_version_id = :vid
    """), {"vid": version_id}).mappings().all()
    return [dict(r) for r in rows]

@router.get("/indications")
def get_indications(session = Depends(get_db)):
    rows = session.execute(text("""
        SELECT * FROM igtr.indication_snapshots
        ORDER BY snapshot_timestamp DESC, rank ASC LIMIT 3
    """)).mappings().all()
    
    if rows:
        return [dict(r) for r in rows]
        
    # Generate on demand if requested and not found recently
    from src.core.indication_engine import IndicationEngine
    res = IndicationEngine.generate_top3_indications(session)
    if res["status"] == "SUCCESS":
        return res["indications"]
    return []

@router.post("/evolution/start")
async def start_sovereign_evolution(req: Request, session = Depends(get_db)):
    from src.core.wave3_risk import InstitutionalRiskEngine
    if InstitutionalRiskEngine.is_frozen(session):
        return JSONResponse(status_code=403, content={"error": "Platform is FROZEN"})
        
    payload = await req.json()
    product_code = payload.get("product")
    assets = payload.get("assets", [])
    
    if not assets:
        return JSONResponse(status_code=400, content={"error": "Nenhum ativo informado para evolucao."})
    
    # Get a valid instance_id and real product_id
    inst_row = session.execute(text("SELECT i.instance_id, t.product_id FROM igtr.setup_instances i JOIN igtr.setup_types t ON i.type_id = t.type_id LIMIT 1")).mappings().fetchone()
    
    if not inst_row:
        # Create a valid structure if DB is empty
        session.execute(text("INSERT INTO igtr.setup_products (product_id, ticker_base, currency, owner_id, version, created_at, updated_at) VALUES ('VAL_TEST', 'TEST.SA', 'BRL', 'SYSTEM', 1, NOW(), NOW()) ON CONFLICT DO NOTHING"))
        session.execute(text("INSERT INTO igtr.setup_types (type_id, product_id, logical_name, owner_id, version, created_at, updated_at) VALUES ('VAL_TYPE', 'VAL_TEST', 'Test Type', 'SYSTEM', 1, NOW(), NOW()) ON CONFLICT DO NOTHING"))
        session.execute(text("INSERT INTO igtr.setup_instances (instance_id, type_id, capital_allocation, max_drawdown_limit, owner_id, version, created_at, updated_at) VALUES ('VAL_INST', 'VAL_TYPE', 15000, 0.15, 'SYSTEM', 1, NOW(), NOW()) ON CONFLICT DO NOTHING"))
        session.commit()
        inst = 'VAL_INST'
        prod = 'VAL_TEST'
    else:
        inst = inst_row["instance_id"]
        prod = inst_row["product_id"]
        
    import uuid
    import json
    from datetime import datetime, timezone
    job_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    session.execute(text("""
        INSERT INTO igtr.setup_mutation_jobs (
            job_id, priority, status, created_at, updated_at, 
            retry_count, version, max_retries, target_instance_id, 
            idempotency_key, correlation_id, owner_id, product_id,
            experiment_id
        )
        VALUES (
            :jid, 1, 'QUEUED', :now, :now, 
            0, 1, 3, :inst, 
            :jid, :jid, 'SYSTEM', :prod,
            :assets_json
        )
    """), {"jid": job_id, "now": now, "inst": inst, "prod": prod, "assets_json": json.dumps(assets)})
    session.commit()
    return {"status": "started", "job_id": job_id}
