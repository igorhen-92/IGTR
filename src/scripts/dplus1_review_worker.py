"""
IGTR D+1 Review Worker
Roda diariamente (cron ou manual) para acompanhar decisoes do dia anterior.

COMO FUNCIONA:
1. Busca decisoes da tabela decision_records que ainda nao tem review
2. Para cada ativo, busca preco real via yfinance
3. Calcula MFE, MAE, se atingiu stop/alvo
4. Classifica resultado como BOM, NEUTRO ou RUIM
5. Persiste na tabela dplus1_reviews

QUANDO RODAR:
- Cron: todo dia util as 19:00 (apos fechamento B3)
- Manual: python src/scripts/dplus1_review_worker.py
"""
import os
import sys
from datetime import datetime, timedelta

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))

from src.core.database_manager import SovereignDatabaseManager


import time
import warnings

def fetch_real_price(ticker: str, retries: int = 3) -> dict:
    """Busca preco real do ativo via yfinance com politica de retry."""
    warnings.filterwarnings("ignore", category=FutureWarning)
    
    try:
        import yfinance as yf
        symbol = f"{ticker}.SA" if not ticker.endswith(".SA") else ticker
        
        for attempt in range(retries):
            try:
                # Ocultar stderr temporariamente se quiser evitar delisted spam
                import sys, os
                with open(os.devnull, 'w') as devnull:
                    old_err = sys.stderr
                    sys.stderr = devnull
                    try:
                        data = yf.download(symbol, period="2d", interval="1d", progress=False)
                    finally:
                        sys.stderr = old_err
                
                if data.empty or len(data) < 1:
                    if attempt < retries - 1:
                        time.sleep(2)
                        continue
                    print(f"  [AVISO] Sem dados para {ticker} (Tentativas esgotadas)")
                    return None
                
                # Pega o ultimo dia disponivel
                last_row = data.iloc[-1]
                
                # Tratar caso yfinance retorne Series/MultiIndex
                c = last_row["Close"]
                h = last_row["High"]
                l = last_row["Low"]
                o = last_row["Open"]
                
                return {
                    "close": float(c.iloc[0] if isinstance(c, pd.Series) else c),
                    "high": float(h.iloc[0] if isinstance(h, pd.Series) else h),
                    "low": float(l.iloc[0] if isinstance(l, pd.Series) else l),
                    "open": float(o.iloc[0] if isinstance(o, pd.Series) else o),
                    "date": str(data.index[-1].date())
                }
            except Exception as e:
                if attempt < retries - 1:
                    time.sleep(2)
                else:
                    print(f"  [ERRO] yfinance falhou para {ticker}: {e}")
                    return None
    except Exception as e:
        print(f"  [ERRO] Falha fatal no módulo yfinance: {e}")
        return None


def classify_result(pnl_pct: float) -> str:
    """Classifica resultado percentual."""
    if pnl_pct >= 1.0:
        return "BOM"
    elif pnl_pct >= -0.5:
        return "NEUTRO"
    else:
        return "RUIM"


def run_dplus1_review():
    """Executa review D+1 para todas as decisoes pendentes."""
    print("=" * 60)
    print("IGTR D+1 REVIEW WORKER")
    print(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print("=" * 60)
    
    db = SovereignDatabaseManager()
    
    # Buscar decisoes pendentes
    pending = db.get_pending_dplus1()
    
    if not pending:
        print("\n[OK] Nenhuma decisao pendente para review D+1.")
        print("     (Decisoes precisam ter pelo menos 12h para serem revisadas)")
        return
    
    print(f"\n[PENDENTES] {len(pending)} decisoes para revisar:")
    
    reviewed = 0
    for dec in pending:
        asset = dec["asset"]
        decision_id = dec["decision_id"]
        entry = dec["entry_price"]
        stop = dec["stop_price"]
        target = dec["target_price"]
        qty = dec["quantidade"] or 0
        
        print(f"\n--- {asset} (ID: {decision_id}) ---")
        print(f"  Entry: R$ {entry:.2f} | Stop: R$ {stop:.2f} | Target: R$ {target:.2f}")
        
        # Buscar preco real
        price_data = fetch_real_price(asset)
        if not price_data:
            print(f"  [SKIP] Sem dados de preco para {asset}")
            continue
        
        close = price_data["close"]
        high = price_data["high"]
        low = price_data["low"]
        
        # Calculos
        # MFE: Maximum Favorable Excursion (melhor preco a favor)
        # MAE: Maximum Adverse Excursion (pior preco contra)
        # Para LONG: MFE = high, MAE = low
        mfe = high
        mae = low
        
        # Verificar se atingiu stop ou alvo
        atingiu_stop = low <= stop
        atingiu_alvo = high >= target
        
        # Resultado real baseado no close
        resultado_real = (close - entry) * qty
        resultado_pct = ((close - entry) / entry) * 100 if entry > 0 else 0
        
        # Classificacao
        classificacao = classify_result(resultado_pct)
        
        print(f"  Preco D+1: R$ {close:.2f} (High: {high:.2f}, Low: {low:.2f})")
        print(f"  MFE: R$ {mfe:.2f} | MAE: R$ {mae:.2f}")
        print(f"  Stop atingido: {'SIM' if atingiu_stop else 'NAO'}")
        print(f"  Alvo atingido: {'SIM' if atingiu_alvo else 'NAO'}")
        print(f"  PnL: R$ {resultado_real:.2f} ({resultado_pct:.2f}%)")
        print(f"  Classificacao: {classificacao}")
        
        # Persistir
        db.record_dplus1_review(
            decision_id=decision_id,
            asset=asset,
            preco_d0=entry,
            preco_d1=close,
            mfe=mfe,
            mae=mae,
            atingiu_stop=atingiu_stop,
            atingiu_alvo=atingiu_alvo,
            resultado_real=resultado_real,
            resultado_pct=resultado_pct,
            classificacao=classificacao
        )
        reviewed += 1
    
    print(f"\n{'=' * 60}")
    print(f"[RESULTADO] {reviewed}/{len(pending)} decisoes revisadas.")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    run_dplus1_review()
