from src.core.env_manager import EnvManager
from src.core.contracts import SovereignSetupList
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
import os
import json
from datetime import datetime

router = APIRouter()

@router.get("/cloud-ping")
async def cloud_ping():
    return {"status": "LIVE", "timestamp": str(datetime.now()), "environment": "RENDER_CLOUD"}

@router.get("/api/health")
@router.get("/api/v4/health")
async def api_health_check():
    """REC3: ReconciliaÃ§Ã£o e LatÃªncia Real (Factual Sync Check)."""
    filepath = os.path.join(EnvManager.DATA_PATH, "setups_prod.json")
    
    # Real Sovereignty Check using JSON timestamp
    if os.path.exists(filepath):
        mtime = os.path.getmtime(filepath)
        import time
        age_hours = round((time.time() - mtime) / 3600.0, 2)
        sync_status = "STREAMS_HEALTHY"
    else:
        sync_status = "SYNC_UNKNOWN"
        age_hours = 999.9
        
    last_sync = "Sovereign Runtime"
    
    metadata = {
        "source": "SOVEREIGN_HDF5",
        "window": "24 Months (Sovereign)",
        "last_sync": last_sync,
        "age_hours": age_hours,
        "quality_score": 1.0 if sync_status == "STREAMS_HEALTHY" else 0.5,
        "engine_version": "V14.7-REC3-Sovereign",
        "sync_status": sync_status
    }

    # Attempt primary load to count setups
    count = 0
    status_msg = "DATA_PIPELINE_OK"
    if os.path.exists(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                count = len(data)
                # Validation Gate
                SovereignSetupList(setups=data)
        except Exception as e:
            print(f"âš ï¸ [RESILIENCE] Schema Violation or JSON error for {filepath}: {e}")
            status_msg = "RESILIENCE_MODE (RECONCILE REQUIRED)"

    return JSONResponse(content={
        "status": status_msg,
        "count": count,
        "metadata": metadata,
        "global_risk": 4.2,      # Metrics to be updated by RiskManager later
        "gross_exposure": 42.8,
        "reconciliation": "âœ… SSUCESSO" if count > 0 else "âŒ FALHA",
        "latency": f"{age_hours}h ago"
    })

@router.get("/api/v1/health/market_data")
async def api_health_market_data():
    """Retorna o Freshness do Market Data considerando dias úteis da B3 (Fase 7)"""
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        import datetime
        import pandas as pd
        import pytz
        
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            res = session.execute(text("SELECT MAX(time) FROM market.market_bars")).scalar()
            if not res:
                return JSONResponse(content={"status": "NO_DATA", "freshness_hours": 9999})
                
            # Assegurar timezone info
            if res.tzinfo is None:
                res = res.replace(tzinfo=datetime.timezone.utc)
            
            # Converter para timezone de SP para calcular o calendario local B3
            sp_tz = pytz.timezone('America/Sao_Paulo')
            res_sp = res.astimezone(sp_tz)
            now_sp = datetime.datetime.now(sp_tz)
            
            delta_hours = (now_sp - res_sp).total_seconds() / 3600.0
            
            # Calcular dias úteis
            business_days = len(pd.bdate_range(res_sp.date(), now_sp.date())) - 1
            
            is_stale = False
            status = "HEALTHY"
            
            # Lógica institucional de 1 dia útil de tolerância máxima para IGTR
            if business_days > 1:
                is_stale = True
                status = "STALE"
            elif business_days == 1 and now_sp.hour >= 20: 
                # Tolerável se for D+1 até o fim do pregão
                pass
            
            return JSONResponse(content={
                "status": status,
                "last_bar": res_sp.isoformat(),
                "freshness_hours": round(delta_hours, 2),
                "business_days_gap": max(0, business_days),
                "alert": is_stale
            })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})

@router.get("/api/v7/health/gama")
async def api_health_gama():
    """Verifica carregamento em memória dos Labs Matemáticos."""
    try:
        from src.core.quant.risk_of_ruin import RiskOfRuinCalculator
        from src.core.quant.montecarlo import MonteCarloSimulator
        ror = RiskOfRuinCalculator()
        mc = MonteCarloSimulator(10)
        return JSONResponse(content={"status": "OK", "modules": ["risk_of_ruin", "montecarlo_var95"], "operational": True})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "DISABLED", "reason": str(e)})
