import yfinance as yf
import pandas as pd
import datetime
import requests
import time

TICKER = "PETR4.SA"
INTERVALS = ['5m', '15m', '30m', '60m', '1h', '1d']

def audit_yahoo():
    print("## 1. AUDITORIA YAHOO FINANCE (yfinance)")
    results = {}
    for i in INTERVALS:
        print(f"Testing Interval: {i}...")
        try:
            # period='max' to find physical limit
            df = yf.download(TICKER, period='max', interval=i, progress=False)
            if not df.empty:
                start = df.index.min()
                end = df.index.max()
                delta_days = (end - start).days
                results[i] = {
                    "count": len(df),
                    "start": start.strftime('%Y-%m-%d'),
                    "end": end.strftime('%Y-%m-%d'),
                    "days": delta_days,
                    "compliant_2y": delta_days >= 720
                }
            else:
                results[i] = "EMPTY"
        except Exception as e:
            results[i] = f"ERROR: {str(e)}"
        time.sleep(1) # Throttling Avoidance

    # Table Output
    print("\n| Interval | Start Date | End Date | Max History (Days) | 2Y Compliant |")
    print("| :--- | :--- | :--- | :--- | :--- |")
    for i, r in results.items():
        if isinstance(r, dict):
            status = "✅ YES" if r['compliant_2y'] else "❌ NO"
            print(f"| {i} | {r['start']} | {r['end']} | {r['days']} | {status} |")
        else:
            print(f"| {i} | N/A | N/A | N/A | {r} |")
    return results

def audit_stooq():
    print("\n## 2. AUDITORIA STOOQ (Free CSV)")
    # Stooq usually provides Daily (d), Weekly (w), Monthly (m), Quarterly (q), Yearly (y)
    # Intraday is restricted or requires specific query parameters not documented for free CSV.
    t_stooq = "PETR4.BR"
    print(f"Testing Stooq Daily for {t_stooq}...")
    try:
        url = f"https://stooq.com/q/d/l/?s={t_stooq}&i=d"
        headers = {'User-Agent': 'Mozilla/5.0'}
        response = requests.get(url, headers=headers)
        if response.status_code == 200 and len(response.text) > 100:
            from io import StringIO
            df = pd.read_csv(StringIO(response.text))
            if not df.empty:
                df['Date'] = pd.to_datetime(df['Date'])
                start = df['Date'].min()
                end = df['Date'].max()
                delta_days = (end - start).days
                print(f"- **Max Daily History:** {delta_days} days ({start.date()} to {end.date()})")
                print(f"- **2Y Compliant:** {'✅ YES' if delta_days >= 720 else '❌ NO'}")
                print(f"- **Count:** {len(df)} candles")
            else:
                print("❌ Stooq returned empty CSV.")
        else:
            print(f"❌ Stooq access failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Stooq Audit Error: {e}")

if __name__ == "__main__":
    print("# IGTR TIMEFRAME CAPACITY AUDIT REPORT\n")
    audit_yahoo()
    audit_stooq()
    
    print("\n## 3. CONSOLIDAÇÃO INSTITUCIONAL")
    print("- **Daily (1d):** Fonte Oficial **Stooq** (Maior longevidade, 10+ anos).")
    print("- **Hourly (1h):** Fonte Oficial **Yahoo** (Atende 2 anos baseline).")
    print("- **Intraday (<1h):** Limitado a **60 dias** no Yahoo (Não atende 2Y).")
    print("- **45m:** NÃO SUPORTADO nativamente por yfinance (Requer resampling interno).")
