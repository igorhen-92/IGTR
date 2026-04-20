import os

def patch_file(filepath):
    if not os.path.exists(filepath): return
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Remove Mocks in Mesa
    mock_str = """        if not rows:
            from fastapi.responses import JSONResponse
            return JSONResponse(content={"status": "PROCESSING", "message": "Render Worker estÃ¡ processando o Engine CÃºbico 68x10x4. Retornando em breve.", "data": []})
            """
    mock_str_2 = """        # Mocking data specifically if the DB is still empty or wave is running as fallback rendering
        if not rows:
            return JSONResponse(content={"status": "PROCESSING", "message": "Render Worker está processando o Engine Cúbico 68x10x4. Retornando em breve.", "data": []})
            """
    mock_str_3 = """        if not rows:
            from fastapi.responses import JSONResponse
            return JSONResponse(content={"status": "PROCESSING", "message": "Render Worker está processando o Engine Cúbico 68x10x4. Retornando em breve.", "data": []})
            """
    content = content.replace(mock_str, "")
    content = content.replace(mock_str_2, "")
    content = content.replace(mock_str_3, "")

    # 2. Rewrite job_status
    import re
    job_match = re.search(r'@app\.get\("/api/v4/evolution/job_status"\).*?return JSONResponse\(content=\{"status": "ERROR", "message": str\(e\)\}\)', content, flags=re.DOTALL)
    if job_match:
        new_job = """@app.get("/api/v4/evolution/job_status")
async def get_evolution_job_status():
    from fastapi.responses import JSONResponse
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            job_res = session.execute(text("SELECT * FROM ops.evolution_jobs ORDER BY date DESC LIMIT 1")).fetchone()
            inc_res = session.execute(text("SELECT COUNT(*) FROM ops.pipeline_incidents")).scalar()
            gpt_res = session.execute(text("SELECT COUNT(*) FROM ai.gemini_opinions")).scalar()
            
            if not job_res:
                return JSONResponse(content={"status": "OK", "job_id": "NENHUM", "gemini_queries": int(gpt_res or 0), "incidents_count": int(inc_res or 0)})
            
            # job_res represents the row
            j_dict = dict(job_res._mapping)
            return JSONResponse(content={
                "status": "OK", 
                "job_id": j_dict.get("id", "UNKNOWN"),
                "scope": j_dict.get("scope", 68),
                "gemini_queries": int(gpt_res or 0),
                "incidents_count": int(inc_res or 0)
            })
    except Exception as e:
        return JSONResponse(content={"status": "ERROR", "message": str(e)})"""
        content = content.replace(job_match.group(0), new_job)
    
    # 3. Rewrite incidents
    inc_match = re.search(r'@app\.get\("/api/v4/evolution/incidents"\)(?!.*?"""W6: Log de incidentes operacionais).*?return JSONResponse\(content=\{"status": "ERROR", "message": str\(e\)\}\)', content, flags=re.DOTALL)
    if inc_match:
        new_inc = """@app.get("/api/v4/evolution/incidents")
async def get_evolution_incidents():
    from fastapi.responses import JSONResponse
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        db = SovereignDatabaseManager()
        res = []
        with db.get_session() as session:
            rows = session.execute(text("SELECT incident_id, setup_id, library_name, root_cause, timestamp FROM ops.pipeline_incidents ORDER BY timestamp DESC LIMIT 50"))
            for r in rows:
                d = dict(r._mapping)
                d["timestamp"] = str(d["timestamp"]) if d.get("timestamp") else None
                res.append(d)
        return JSONResponse(content={"status": "OK", "data": res})
    except Exception as e:
        return JSONResponse(content={"status": "ERROR", "message": str(e)})"""
        content = content.replace(inc_match.group(0), new_inc)
        
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

patch_file("src/dashboard/app.py")
patch_file("src/dashboard/app_sanity.py")
