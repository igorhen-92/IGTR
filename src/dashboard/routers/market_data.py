from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
import os
import json
from datetime import datetime

router = APIRouter()

@router.post("/api/v1/sync/market_data")
async def api_sync_market_data(request: Request):
    """Fase A: Endpoint Seguro para CRON Job do Render."""
    auth_header = request.headers.get("Authorization")
    expected_token = os.environ.get("SYNC_API_KEY", "igtr_sync_cron_v1")
    if not auth_header or auth_header != f"Bearer {expected_token}":
        return JSONResponse(status_code=401, content={"status": "ERROR", "message": "Unauthorized CRON access"})
    
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from src.services.ingestion.ingestion_manager import IngestionManager
        from src.models.market import Instrument
        import asyncio
        from concurrent.futures import ThreadPoolExecutor
        
        db = SovereignDatabaseManager()
        ing_manager = IngestionManager()
        
        def run_sync():
            with db.get_session() as session:
                instruments = session.query(Instrument).filter(Instrument.asset_class == "STOCK").all()
                if not instruments:
                    return {"status": "NO_INSTRUMENTS"}
                return ing_manager.run_institutional_sync(instruments, session)
                
        loop = asyncio.get_event_loop()
        results = await loop.run_in_executor(ThreadPoolExecutor(), run_sync)
        
        return JSONResponse(content={"status": "OK", "results": results})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})

@router.get("/api/v4/products")
async def api_get_products():
    """Retorna o Cadastro de Setup Types from quant.setup_types_registry"""
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        import json
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            # Refined query to avoid JSON path errors
            sql = text("""
                SELECT p.id, p.type_name, p.product, p.description, p.required_libraries, p.required_metrics,
                       p.trade_type, p.exchange, p.initial_capital, p.sub_parameters,
                       COALESCE((
                           SELECT SUM(CAST(v.net_profit AS FLOAT)) 
                           FROM quant.evolution_variants v 
                           WHERE (v.parameters_json::jsonb->>'product') = p.product 
                           AND v.is_promoted = true
                       ), 0) as desempenho_atual
                FROM quant.setup_types_registry p 
                ORDER BY p.id
            """)
            rows = session.execute(sql).fetchall()
            
            data = []
            for r in rows:
                data.append({
                    "id": r[0],
                    "type_name": r[1],
                    "product": r[2],
                    "description": r[3],
                    "libraries": json.loads(r[4]) if r[4] and isinstance(r[4], str) else (r[4] or {}),
                    "metrics": json.loads(r[5]) if r[5] and isinstance(r[5], str) else (r[5] or {}),
                    "trade_type": r[6],
                    "exchange": r[7],
                    "initial_capital": float(r[8]) if r[8] else 0.0,
                    "sub_parameters": json.loads(r[9]) if r[9] and isinstance(r[9], str) else (r[9] or {}),
                    "desempenho_atual": float(r[10]) if r[10] else 0.0
                })
            return JSONResponse(content={"status": "OK", "data": data})
    except Exception as e:
        print(f"[API ERROR] /api/v4/products: {e}")
        return JSONResponse(content={"status": "ERROR", "message": str(e)}, status_code=500)

@router.post("/api/v4/products")
async def api_create_product(request: Request):
    """Permite cadastrar novos produtos quantitativos via Dashboard."""
    try:
        data = await request.json()
        from src.core.database_manager import SovereignDatabaseManager
        from src.models.setups import SetupTypeRegistry
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            new_prod = SetupTypeRegistry(
                type_name=data.get('type_name', f"T-{data.get('product')}"),
                product=data.get('product', 'UNNAMED_ASSET'),
                description=data.get('description', 'Produto Cadastrado via Interface'),
                trade_type=data.get('trade_type', 'Swing'),
                exchange=data.get('exchange', 'B3'),
                initial_capital=float(data.get('initial_capital', 15000.0)),
                sub_parameters=data.get('sub_parameters', {}),
                required_libraries={},
                required_metrics={}
            )
            session.add(new_prod)
            session.commit()
            return JSONResponse(content={"status": "OK", "message": "Produto cadastrado com sucesso", "product_id": new_prod.id})
    except Exception as e:
        return JSONResponse(content={"status": "ERROR", "message": str(e)}, status_code=500)

@router.delete("/api/v4/products/{product_id}")
async def api_delete_product(product_id: int):
    """Exclui um produto quantitativo."""
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from src.models.setups import SetupTypeRegistry
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            prod = session.query(SetupTypeRegistry).filter(SetupTypeRegistry.id == product_id).first()
            if prod:
                session.delete(prod)
                session.commit()
                return JSONResponse(content={"status": "OK", "message": "Produto excluído"})
            return JSONResponse(status_code=404, content={"status": "ERROR", "message": "Produto não encontrado"})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})

@router.put("/api/v4/products/{product_id}")
async def api_update_product(product_id: int, request: Request):
    """Atualiza um produto quantitativo existente."""
    try:
        data = await request.json()
        from src.core.database_manager import SovereignDatabaseManager
        from src.models.setups import SetupTypeRegistry
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            prod = session.query(SetupTypeRegistry).filter(SetupTypeRegistry.id == product_id).first()
            if not prod:
                return JSONResponse(status_code=404, content={"status": "ERROR", "message": "Produto não encontrado"})
            
            prod.type_name = data.get('type_name', prod.type_name)
            prod.product = data.get('product', prod.product)
            prod.trade_type = data.get('trade_type', prod.trade_type)
            prod.exchange = data.get('exchange', prod.exchange)
            prod.initial_capital = float(data.get('initial_capital', prod.initial_capital))
            prod.sub_parameters = data.get('sub_parameters', prod.sub_parameters)
            
            session.commit()
            return JSONResponse(content={"status": "OK", "message": "Produto atualizado com sucesso"})
    except Exception as e:
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})
