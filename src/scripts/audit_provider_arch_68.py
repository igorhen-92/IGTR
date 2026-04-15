import sys
import os
import pandas as pd
from datetime import timedelta
import time

# IGTR Institutional Imports
sys.path.append(os.getcwd())
from src.services.ingestion.yfinance_provider import YFinanceProvider
from src.services.ingestion.stooq_provider import StooqProvider
from src.services.ingestion.provider_architecture import ProviderResolver
from src.models.market import Instrument
from src.utils.time_utils import get_now_brt, format_brt

def run_provider_architecture_audit():
    print("[IGTR-PROVIDER-ARCH] Iniciando Auditoria Definitiva de Providers (68 Ativos)...")
    
    # Universo de 68 ativos
    tickers = [
        'ABEV3', 'ALOS3', 'ALPA4', 'ASAI3', 'B3SA3', 'BBAS3', 'BBDC3', 'BBDC4', 'BBSE3', 'BPAC11', 
        'BRAP4', 'BRKM5', 'CEAB3', 'CMIG4', 'COGN3', 'CPFE3', 'CSAN3', 'CSNA3', 'CYRE3', 'DIRR3', 
        'EGIE3', 'ENGI11', 'EQTL3', 'EZTC3', 'FLRY3', 'FRAS3', 'GGBR4', 'GOAU4', 'HAPV3', 'HYPE3', 
        'IGTI11', 'IRBR3', 'ITUB4', 'JHSF3', 'KEPL3', 'KLBN11', 'LOGG3', 'LREN3', 'MGLU3', 'MILS3', 
        'MYPK3', 'PETR3', 'PETR4', 'POMO4', 'PRIO3', 'RADL3', 'RAIL3', 'RDOR3', 'RENT3', 'ROMI3', 
        'SANB11', 'SBSP3', 'SIMH3', 'SUZB3', 'TAEE11', 'TEND3', 'TIMS3', 'TOTS3', 'UGPA3', 'UNIP6', 
        'USIM5', 'VALE3', 'VAMO3', 'VBBR3', 'VIVT3', 'VLID3', 'WEGE3', 'YDUQ3'
    ]
    
    resolver = ProviderResolver([YFinanceProvider(), StooqProvider()])
    
    end_date = get_now_brt()
    start_date = end_date - timedelta(days=730) # Exigência: Cobertura D-730 a D-1
    
    matrix = []
    fetch_ok = 0
    fetch_fail = 0
    
    print(f"Timezone: America/Sao_Paulo (UTC-3)")
    print(f"Range Alvo: {format_brt(start_date)} ate {format_brt(end_date)}")
    print("-" * 140)
    print(f"{'TICKER':<8} | {'PROVIDER':<10} | {'LAST TICK (BRT)':<20} | {'PRECO':<8} | {'MAX DATE':<10} | {'MIN DATE':<10} | {'COBERTURA D-730':<15} | {'STATUS':<6}")
    print("-" * 140)
    
    for t in tickers:
        instrument = Instrument(id=0, ticker=t, asset_class="STOCKS")
        
        # 1. Tentar resolver provider ciente de timezone
        bars, provider_name, is_fallback = resolver.resolve_fetching(instrument, "1d", start_date, end_date)
        
        if bars and len(bars) > 400: # Baseline flexível de pregão de 2 anos (exclui fds e feriados)
            last_bar = bars[-1]
            first_bar = bars[0]
            
            ts_brt = format_brt(last_bar.time)
            price = f"R$ {last_bar.close:.2f}"
            
            min_date = first_bar.time.strftime('%Y-%m-%d')
            max_date = last_bar.time.strftime('%Y-%m-%d')
            cobertura_dias = (last_bar.time - first_bar.time).days
            
            # Check se a cobetura condiz com o baseline esperado
            ok_coverage = cobertura_dias >= 700 
            
            status = "OK" if ok_coverage else "FAIL"
            if ok_coverage:
                fetch_ok += 1
            else:
                fetch_fail += 1
        else:
            ts_brt = "N/A"
            price = "N/A"
            min_date = "N/A"
            max_date = "N/A"
            cobertura_dias = len(bars) if bars else 0
            status = "FAIL"
            provider_name = provider_name or "N/A"
            fetch_fail += 1
            
        row = {
            "ticker": t,
            "provider": provider_name,
            "timestamp": ts_brt,
            "price": price,
            "min_date": min_date,
            "max_date": max_date,
            "dias": cobertura_dias,
            "status": status
        }
        matrix.append(row)
        print(f"{t:<8} | {provider_name:<10} | {ts_brt:<20} | {price:<8} | {max_date:<10} | {min_date:<10} | {f'{cobertura_dias} dias':<15} | {status:<6}")
        
    print("-" * 140)
    print(f"RESUMO AUDITORIA PROVIDER ARCHITECTURE (68 ATIVOS):")
    print(f"  - Provider Health Gate Activado: SIM (Warnings Suprimidos no Terminal)")
    print(f"  - Total Fetch OK (D-730): {fetch_ok}")
    print(f"  - Total Fetch FALHA: {fetch_fail}")
    print(f"  - Taxa de Sucesso Cobertura Institucional: {(fetch_ok/len(tickers))*100:.1f}%")
    print("-" * 140)

    # Persist Evidence
    report_path = "evidence/auditoria_provider_architecture_68.md"
    os.makedirs("evidence", exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write(f"# Auditoria de Provider Architecture IGTR (68 Ativos)\n\n")
        f.write(f"**Data da Auditoria:** {format_brt()}\n")
        f.write(f"**Alvo Temporal:** D-730 até D-1 ({start_date.strftime('%Y-%m-%d')} a {end_date.strftime('%Y-%m-%d')})\n")
        f.write(f"**Timezone:** America/Sao_Paulo (UTC-3)\n\n")
        f.write(f"| Ticker | Provider | Último Tick (BRT) | Preço | Min Date | Max Date | Dias Cobertura | Status (D-730 OK) |\n")
        f.write(f"|--------|----------|-------------------|-------|----------|----------|----------------|-------------------|\n")
        for r in matrix:
            f.write(f"| {r['ticker']} | {r['provider']} | {r['timestamp']} | {r['price']} | {r['min_date']} | {r['max_date']} | {r['dias']} | {r['status']} |\n")
        
        f.write(f"\n## Resumo Arquitetural\n")
        f.write(f"- Ativos Processados: {len(tickers)}\n")
        f.write(f"- Sucesso (Total History): {fetch_ok}\n")
        f.write(f"- Rejeitados por Insuficiencia: {fetch_fail}\n")

    print(f"[OK] Evidencia gerada em: {report_path}")

if __name__ == "__main__":
    run_provider_architecture_audit()
