import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
import pandas as pd

load_dotenv('infra/Config/.env')
db_url = os.getenv('DATABASE_URL')

if not db_url:
    print('DATABASE_URL NA COFIG .ENV ESTA VAZIO!')
    exit(1)

# Render uses Postgres
engine = create_engine(db_url)

with engine.connect() as conn:
    print('=============================================')
    print('1. TABELAS NO SCHEMA PUBLIC')
    print('=============================================')
    tables = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")).fetchall()
    for t in tables:
        print(f'- {t[0]}')
        
    print('\n=============================================')
    print('2. VERIFICAÇÃO DE market_bars')
    print('=============================================')
    if 'market_bars' not in [t[0] for t in tables]:
        print('FALHA CRITICA: Tabela market_bars NÃO EXISTE no banco Render!')
    else:
        print('TABELA market_bars EXISTE.')
        
        print('\n=============================================')
        print('3. CONTAGEM TOTAL (COUNT(*))')
        print('=============================================')
        count = conn.execute(text('SELECT COUNT(*) FROM market_bars')).scalar()
        print(f'TOTAL ROWS: {count}')
        
        print('\n=============================================')
        print('4. TIMESTAMP MÁXIMO (MAX(time))')
        print('=============================================')
        max_time = conn.execute(text('SELECT MAX(time) FROM market_bars')).scalar()
        if max_time:
            print(f'MAX_TIMESTAMP BRUTO: {max_time}')
        else:
            print('MAX_TIMESTAMP BRUTO: NULL')
            
        print('\n=============================================')
        print('5. AMOSTRA REAL (LIMIT 5)')
        print('=============================================')
        try:
            df = pd.read_sql(text('SELECT * FROM market_bars LIMIT 5'), conn)
            print(df.to_string())
        except Exception as e:
            print(f'ERRO AO LER LINHAS: {e}')
