import re

app_path = r'C:\Projetos\IGTR\src\dashboard\routers\health.py'
with open(app_path, 'r', encoding='utf-8') as f:
    content = f.read()

# I will replace the health market_data endpoint to use pandas bdate_range
old_code = '''
@router.get("/api/v1/health/market_data")
async def api_health_market_data():
    \"\"\"Fase A: Endpoint de Diagnóstico de Freshness D+1\"\"\"
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        import datetime
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            # Reconciliação Soberana SSOT: Usa market.market_bars
            res = session.execute(text("SELECT MAX(time) FROM market_bars")).scalar()
            if not res:
                return JSONResponse(content={"status": "NO_DATA", "freshness_hours": 9999})
            
            # Assegurar timezone info (geralmente UTC ou locallize)
            if res.tzinfo is None:
                res = res.replace(tzinfo=datetime.timezone.utc)
                
            now = datetime.datetime.now(datetime.timezone.utc)
            delta = now - res
            hours = delta.total_seconds() / 3600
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

new_code = '''
@router.get("/api/v1/health/market_data")
async def api_health_market_data():
    \"\"\"Fase A: Endpoint de Diagnóstico de Freshness D+1 (Business Days B3)\"\"\"
    try:
        from src.core.database_manager import SovereignDatabaseManager
        from sqlalchemy import text
        import datetime
        import pandas as pd
        import pytz
        
        db = SovereignDatabaseManager()
        with db.get_session() as session:
            # Reconciliação Soberana SSOT: Usa market.market_bars
            res = session.execute(text("SELECT MAX(time) FROM market_bars")).scalar()
            if not res:
                return JSONResponse(content={"status": "NO_DATA", "freshness_hours": 9999, "alert": True})
            
            # Assegurar timezone info
            if res.tzinfo is None:
                res = res.replace(tzinfo=datetime.timezone.utc)
            
            # Converter para timezone de SP para calcular o calendario local B3
            sp_tz = pytz.timezone('America/Sao_Paulo')
            res_sp = res.astimezone(sp_tz)
            now_sp = datetime.datetime.now(sp_tz)
            
            delta_hours = (now_sp - res_sp).total_seconds() / 3600
            
            # Calcular dias uteis entre a ultima barra e agora
            # Se a diferenca for de 0 ou 1 dias uteis, esta OK. Se for > 1 dia util, e STALE.
            # Ignora feriados especificos por enquanto, mas trata sabado/domingo.
            business_days = len(pd.bdate_range(res_sp.date(), now_sp.date())) - 1
            
            # Lógica de mercado:
            # Se for fds, business_days pode ser 0 e hours alto.
            # A regra institucional IGTR D-1 indica que o atraso eh critico se houver mais de 1 dia util de gap.
            is_stale = False
            status = "HEALTHY"
            
            if business_days > 1:
                is_stale = True
                status = "STALE"
            elif business_days == 1 and now_sp.hour >= 20: # Ja acabou o pregao do dia corrente e a base continua D-1
                # Mas a ingestao e D+1. Entao eh toleravel ate o fechamento do dia.
                pass
            
            # Detalhe extra: Provider offline ou feriado (business days mask). 
            # Como a ingestao e ao fim do dia, business_days > 1 garante protecao de FDS.
            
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
'''

content = content.replace(old_code.strip(), new_code.strip())

with open(app_path, 'w', encoding='utf-8') as f:
    f.write(content)
print('Patched health.py for B3 freshness')
