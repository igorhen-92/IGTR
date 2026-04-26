import sys

content = open('src/dashboard/app.py', 'r', encoding='utf-8').read()
start_marker = 'async def get_evolution_waves_summary():'
end_marker = 'return JSONResponse(content={"status": "OK", "data": res})'
start_idx = content.find(start_marker)
end_idx = content.find(end_marker, start_idx) + len(end_marker)

new_func = """async def get_evolution_waves_summary():
    \"\"\"Retorna sumario agregado de historia das ondas evolutivas para Visual Storytelling.\"\"\"
    from fastapi.responses import JSONResponse
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        
        db = SovereignDatabaseManager()
        res = []
        with db.get_session() as session:
            # Query agregada otimizada sem CAST quebra-indice
            query = text('''
                SELECT 
                    w.id as wave_id, w.wave_number, w.status, w.goal, w.created_at, w.finished_at,
                    COUNT(v.id) as total_tests,
                    COALESCE(SUM(CASE WHEN v.is_shortlisted = true THEN 1 ELSE 0 END), 0) as passed_shortlist,
                    COALESCE(SUM(CASE WHEN v.is_promoted = true THEN 1 ELSE 0 END), 0) as promoted_top5,
                    COUNT(DISTINCT split_part(v.variant_name, '_', 1)) as distinct_assets
                FROM quant.evolution_waves w
                LEFT JOIN quant.evolution_variants v ON v.wave_id = w.id
                GROUP BY w.id, w.wave_number, w.status, w.goal, w.created_at, w.finished_at
                ORDER BY w.created_at DESC LIMIT 100
            ''')
            waves_data = session.execute(query).fetchall()
            
            for w in waves_data:
                w_id = w.wave_id
                distinct_assets_count = w.distinct_assets if w.distinct_assets else 0
                
                if distinct_assets_count > 1:
                    inferred_asset = f"Global Scope ({distinct_assets_count} Ativos)"
                elif distinct_assets_count == 1:
                    asset_sample = session.execute(text("SELECT variant_name FROM quant.evolution_variants WHERE wave_id = :w_id LIMIT 1"), {"w_id": w_id}).fetchone()
                    inferred_asset = asset_sample[0].split("_")[0] if asset_sample else "Desconhecido"
                else:
                    if w.status == 'COMPLETED':
                        inferred_asset = "Skipped (Insufficient Market Data)"
                    else:
                        inferred_asset = "Em Inicializacao"
                    
                w_data = {
                    "wave_id": w_id,
                    "wave_number": w.wave_number,
                    "status": w.status,
                    "goal": w.goal,
                    "asset": inferred_asset,
                    "created_at": w.created_at.isoformat() if w.created_at else None,
                    "finished_at": w.finished_at.isoformat() if w.finished_at else None,
                    "total_tests": w.total_tests,
                    "passed_shortlist": int(w.passed_shortlist),
                    "promoted": int(w.promoted_top5)
                }
                res.append(w_data)
        
        return JSONResponse(content={"status": "OK", "data": res})"""

with open('src/dashboard/app.py', 'w', encoding='utf-8') as f:
    f.write(content[:start_idx] + new_func + content[end_idx:])
print('Function replaced')
