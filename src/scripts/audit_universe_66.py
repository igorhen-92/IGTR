import sys
import os
import pandas as pd
from datetime import timedelta
import time

# IGTR Institutional Imports
sys.path.append(os.getcwd())
from src.services.ingestion.yfinance_provider import YFinanceProvider
from src.models.market import Instrument
from src.utils.time_utils import get_now_brt, format_brt

def run_universe_audit():
    print("[IGTR-AUDIT-66] Iniciando Auditoria do Universo Institucional...")
    
    # Lista extraída do banco de governança (68 ativos)
    tickers = [
        'ABEV3', 'ALOS3', 'ALPA4', 'ASAI3', 'B3SA3', 'BBAS3', 'BBDC3', 'BBDC4', 'BBSE3', 'BPAC11', 
        'BRAP4', 'BRKM5', 'CEAB3', 'CMIG4', 'COGN3', 'CPFE3', 'CSAN3', 'CSNA3', 'CYRE3', 'DIRR3', 
        'EGIE3', 'ENGI11', 'EQTL3', 'EZTC3', 'FLRY3', 'FRAS3', 'GGBR4', 'GOAU4', 'HAPV3', 'HYPE3', 
        'IGTI11', 'IRBR3', 'ITUB4', 'JHSF3', 'KEPL3', 'KLBN11', 'LOGG3', 'LREN3', 'MGLU3', 'MILS3', 
        'MYPK3', 'PETR3', 'PETR4', 'POMO4', 'PRIO3', 'RADL3', 'RAIL3', 'RDOR3', 'RENT3', 'ROMI3', 
        'SANB11', 'SBSP3', 'SIMH3', 'SUZB3', 'TAEE11', 'TEND3', 'TIMS3', 'TOTS3', 'UGPA3', 'UNIP6', 
        'USIM5', 'VALE3', 'VAMO3', 'VBBR3', 'VIVT3', 'VLID3', 'WEGE3', 'YDUQ3'
    ]
    
    provider = YFinanceProvider()
    end_date = get_now_brt()
    start_date = end_date - timedelta(days=5) # Janela curta para velocidade
    
    matrix = []
    fetch_ok = 0
    fetch_fail = 0
    
    # Formatação de cabeçalho do log
    print(f"Timezone: America/Sao_Paulo (UTC-3)")
    print(f"Data Base: {format_brt(end_date)}")
    print("-" * 100)
    print(f"{'TICKER':<10} | {'PROVIDER':<10} | {'TIMESTAMP (BRT)':<20} | {'PREÇO':<8} | {'STATUS':<6}")
    print("-" * 100)
    
    for t in tickers:
        instrument = Instrument(id=0, ticker=t, asset_class="STOCKS")
        try:
            # Símbolo institucional vs técnico
            symbol_technical = f"{t}.SA"
            
            bars = provider.fetch_historical_bars(instrument, "1h", start_date, end_date)
            
            if bars:
                last_bar = bars[-1]
                ts_brt = format_brt(last_bar.time)
                price = f"R$ {last_bar.close:.2f}"
                status = "OK"
                fetch_ok += 1
            else:
                ts_brt = "N/A"
                price = "N/A"
                status = "FALHA"
                fetch_fail += 1
            
            row = {
                "ticker": t,
                "technical": symbol_technical,
                "provider": provider.source_name,
                "timestamp": ts_brt,
                "price": price,
                "status": status,
                "msg": "" if status == "OK" else "Zero bars returned"
            }
            matrix.append(row)
            print(f"{t:<10} | {provider.source_name:<10} | {ts_brt:<20} | {price:<8} | {status:<6}")
            
        except Exception as e:
            fetch_fail += 1
            matrix.append({
                "ticker": t,
                "technical": f"{t}.SA",
                "provider": provider.source_name,
                "timestamp": "N/A",
                "price": "N/A",
                "status": "ERRO",
                "msg": str(e)
            })
            print(f"{t:<10} | {provider.source_name:<10} | {'N/A':<20} | {'N/A':<8} | ERRO ({str(e)[:15]})")
        
        time.sleep(0.5) # Respeitar rate limit
    
    print("-" * 100)
    print(f"RESUMO AUDITORIA COMPLETA:")
    print(f"  - Total Ativos Esperados: 66 (Auditados: {len(tickers)})")
    print(f"  - Total Fetch OK: {fetch_ok}")
    print(f"  - Total Fetch FALHA/ERRO: {fetch_fail}")
    print(f"  - Taxa de Sucesso: {(fetch_ok/len(tickers))*100:.1f}%")
    print("-" * 100)

    # Gerar evidência Markdown
    report_path = "evidence/auditoria_universo_66.md"
    os.makedirs("evidence", exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"# Auditoria de Universo Institucional IGTR (66 Ativos)\n\n")
        f.write(f"**Data da Auditoria:** {format_brt()}\n")
        f.write(f"**Timezone:** America/Sao_Paulo (UTC-3)\n\n")
        f.write(f"| Ticker Institucional | Ticker Técnico | Provider | Timestamp (BRT) | Preço | Status |\n")
        f.write(f"|-----------------------|----------------|----------|-----------------|-------|--------|\n")
        for r in matrix:
            f.write(f"| {r['ticker']} | {r['technical']} | {r['provider']} | {r['timestamp']} | {r['price']} | {r['status']} |\n")
        
        f.write(f"\n## Resumo\n")
        f.write(f"- Ativos Processados: {len(tickers)}\n")
        f.write(f"- Sucesso: {fetch_ok}\n")
        f.write(f"- Falha: {fetch_fail}\n")

    print(f"✅ Evidência gerada em: {report_path}")

if __name__ == "__main__":
    run_universe_audit()
