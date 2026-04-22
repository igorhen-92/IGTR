with open('src/dashboard/app.py', 'r', encoding='utf-8') as f:
    text = f.read()

target1 = """@app.get("/api/v14/setup/{setup_id}")
@app.get("/api/v4/setup/{setup_id}")
async def api_get_setup_detail_v14(setup_id: str):
    \"\"\"REC3 Detailed Setup Analysis (V14 Standard).\"\"\"
    filepath = os.path.join(EnvManager.DATA_PATH, "setups_prod.json")"""

replacement1 = """@app.get("/api/v14/setup/{setup_id}")
@app.get("/api/v4/setup/{setup_id}")
async def api_get_setup_detail_v14(setup_id: str):
    \"\"\"REC3 Detailed Setup Analysis (V14 Standard / TRUEHPC).\"\"\"
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            v_data = session.execute(text("SELECT parameters_json, net_profit FROM quant.evolution_variants WHERE variant_name = :vid"), {"vid": setup_id}).fetchone()
            if v_data:
                p_json = v_data[0]
                setup = {
                    "id": setup_id,
                    "name": "HPC ELITE " + str(p_json.get("asset", "")),
                    "asset": p_json.get("asset", ""),
                    "timeframe": "1H",
                    "net_profit_brl": float(v_data[1] or 0.0),
                    "profit_factor": float(p_json.get("profit_factor", 0.0)),
                    "total_trades": p_json.get("total_trades", 0),
                    "expectancy_brl": p_json.get("expectancy_brl", 0.0),
                    "winrate_pct": p_json.get("return_pct", 0.0),
                    "metrics": p_json.get("metrics", {})
                }
                for k, v in p_json.items():
                    setup[k] = v
                    
                # Fix for the UI frontend mapping requirements
                setup["trades_list"] = p_json.get("trades_list", [])
                
                return JSONResponse(content={"status": "OK", "data": setup})
    except Exception as e:
        print(f"DB Setup Route Error: {e}")

    filepath = os.path.join(EnvManager.DATA_PATH, "setups_prod.json")"""

text = text.replace(target1, replacement1)

target2 = """        db_setups.sort(key=lambda x: x["asset"])
        # Prioritize live database setups on top!
        light_data = db_setups + light_data"""

replacement2 = """        db_setups.sort(key=lambda x: x["asset"])
        # Override legacy data entirely to strictly enforce Hard Reality Gate!
        light_data = db_setups"""

text = text.replace(target2, replacement2)

with open('src/dashboard/app.py', 'w', encoding='utf-8') as f:
    f.write(text)
print('Patch success!')
