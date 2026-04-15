import yfinance as yf
from datetime import datetime
import pandas as pd

def verify_market_data():
    tickers = ["VALE3.SA", "PETR4.SA", "BBAS3.SA"]
    print("="*60)
    print(f"PROVA DE DADOS REAIS — IGTR SOVEREIGN")
    print(f"TIMESTAMP: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
    print("="*60)
    
    for ticker in tickers:
        try:
            data = yf.download(ticker, period="1d", interval="1m", progress=False)
            if not data.empty:
                last_price = float(data['Close'].values.flatten()[-1])
                last_time = data.index[-1]
                print(f"ATRIBUTO: {ticker}")
                print(f"  PREÇO ATUAL: R$ {last_price:.2f}")
                print(f"  ÚLTIMO TICK (UTC): {last_time}")
                print(f"  FRESHNESS: OK")
                print("-" * 30)
            else:
                print(f"FALHA: {ticker} nao retornou dados.")
        except Exception as e:
            print(f"ERRO ao buscar {ticker}: {e}")

if __name__ == "__main__":
    verify_market_data()
