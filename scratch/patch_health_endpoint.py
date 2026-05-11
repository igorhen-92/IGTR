import os

app_path = r'C:\Projetos\IGTR\src\dashboard\app.py'
with open(app_path, 'r', encoding='utf-8') as f:
    content = f.read()

new_endpoint = '''

@app.get("/api/v1/health/market_data")
async def api_health_market_data():
    \"\"\"Retorna o Freshness do Market Data\"\"\"
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        import datetime
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            res = session.execute(text("SELECT MAX(time) FROM market.market_bars")).scalar()
            if not res:
                return JSONResponse(content={"status": "NO_DATA", "freshness_hours": 9999})
                
            # res might be datetime with timezone
            now = datetime.datetime.now(datetime.timezone.utc)
            if res.tzinfo is None:
                res = res.replace(tzinfo=datetime.timezone.utc)
                
            delta = now - res
            hours = delta.total_seconds() / 3600.0
            status = "HEALTHY" if hours <= 48 else "STALE"
            
            return JSONResponse(content={
                "status": status,
                "last_bar": res.isoformat(),
                "freshness_hours": round(hours, 2),
                "alert": hours > 48
            })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"status": "ERROR", "message": str(e)})

'''

target_string = '''@app.post("/api/v1/sync/market_data")'''

if target_string in content and new_endpoint not in content:
    content = content.replace(target_string, new_endpoint + target_string)
    with open(app_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Success")
else:
    print("Target not found or already added")
