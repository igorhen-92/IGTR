import os

app_path = "src/dashboard/app.py"
with open(app_path, "a", encoding="utf-8") as f:
    f.write('''

@app.get("/api/v4/evolution/job_status")
async def get_evolution_job_status():
    try:
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()
        dsn = str(db.engine.url)
        if dsn.startswith("sqlite"):
            import sqlite3
            db_path = dsn.replace("sqlite:///", "")
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            cur.execute("SELECT * FROM evolution_jobs ORDER BY date DESC LIMIT 1")
            job = cur.fetchone()
            if not job:
                return JSONResponse(content={"status": "OK", "job_id": "NENHUM", "gpt_queries": 0, "incidents_count": 0})
                
            cur.execute("SELECT COUNT(*) as incident_count FROM pipeline_incidents")
            inc_row = cur.fetchone()
            inc = inc_row["incident_count"] if inc_row else 0
            cur.execute("SELECT COUNT(*) as gpt_count FROM gpt_opinions")
            gpt_row = cur.fetchone()
            gpt = gpt_row["gpt_count"] if gpt_row else 0
            
            return JSONResponse(content={
                "status": "OK", 
                "job_id": job["id"],
                "scope": job["scope"],
                "gpt_queries": gpt,
                "incidents_count": inc
            })
        return JSONResponse(content={"status": "OK"})
    except Exception as e:
        return JSONResponse(content={"status": "ERROR", "message": str(e)})

@app.get("/api/v4/evolution/incidents")
async def get_evolution_incidents():
    try:
        from src.core.database_manager import SovereignDatabaseManager
        db = SovereignDatabaseManager()
        dsn = str(db.engine.url)
        res = []
        if dsn.startswith("sqlite"):
            import sqlite3
            db_path = dsn.replace("sqlite:///", "")
            conn = sqlite3.connect(db_path)
            conn.row_factory = sqlite3.Row
            cur = conn.cursor()
            try:
                cur.execute("SELECT incident_id, setup_id, library_name, root_cause, timestamp FROM pipeline_incidents ORDER BY timestamp DESC LIMIT 50")
                for row in cur.fetchall():
                    res.append(dict(row))
            except Exception:
                pass
        return JSONResponse(content={"status": "OK", "data": res})
    except Exception as e:
        return JSONResponse(content={"status": "ERROR", "message": str(e)})
''')
print("Rotas apendadas com sucesso!")
