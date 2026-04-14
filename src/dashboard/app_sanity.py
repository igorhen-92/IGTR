from fastapi import FastAPI
from datetime import datetime

app = FastAPI(title="IGTR SANITY CHECK")

@app.get("/")
async def root():
    return {"status": "LIVE", "msg": "IGTR Infrastructure is Operational", "time": str(datetime.now())}

@app.get("/api/health")
@app.get("/api/v4/cockpit/views")
async def health():
    return {"status": "OK", "diagnostic": "Sanity Mode Active"}
