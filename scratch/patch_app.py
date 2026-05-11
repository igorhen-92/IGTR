import os

app_path = r'C:\Projetos\IGTR\src\dashboard\app.py'
with open(app_path, 'r', encoding='utf-8') as f:
    content = f.read()

new_endpoint = '''

@app.post("/api/v1/sync/market_data")
async def api_sync_market_data(request: Request):
    \"\"\"Fase A: Endpoint Seguro para CRON Job do Render.\"\"\"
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

'''

target_string = '''def _strip_trades(data_list):'''

if target_string in content:
    content = content.replace(target_string, new_endpoint + target_string)
    with open(app_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Success")
else:
    print("Target not found")
