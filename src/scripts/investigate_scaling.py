import json
import os
import pandas as pd

SETUPS_PATH = 'src/dashboard/data/hml/setups_prod.json'

def full_audit():
    with open(SETUPS_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Preços de referência (médios 2024-2025)
    market_ref = {
        'PETR4': 37.5,
        'ITUB4': 40.0,
        'VALE3': 65.0,
        'BBDC4': 11.5,
        'B3SA3': 15.0,
        'ABEV3': 12.0
    }

    stats = {
        "total_trades": 0,
        "clean_trades": 0,
        "scaled_trades": 0,
        "ratio_distribution": []
    }

    suspicious_samples = []

    for setup in data:
        asset = setup.get('asset')
        if asset not in market_ref: continue
        
        ref = market_ref[asset]
        for trade in setup.get('trades_list', []):
            price = trade.get('entry_price')
            if price == 0: continue
            
            ratio = price / ref
            stats["total_trades"] += 1
            
            if 0.5 <= ratio <= 2.0:
                stats["clean_trades"] += 1
            else:
                stats["scaled_trades"] += 1
                if len(suspicious_samples) < 20:
                    suspicious_samples.append({
                        "setup": setup['id'],
                        "asset": asset,
                        "ticket": trade.get('ticket'),
                        "price": price,
                        "market_ref": ref,
                        "ratio": ratio
                    })

    print(f"📊 [ESTATÍSTICAS DE INTEGRIDADE]")
    print(f"Total Trades Analisados (Amostra 6 Ativos): {stats['total_trades']}")
    print(f"Trades Íntegros (Ratio ~1.0): {stats['clean_trades']}")
    print(f"Trades Suspeitos (Fora do range 0.5-2.0): {stats['scaled_trades']}")
    print(f"Percentual de Corrupção: {(stats['scaled_trades']/stats['total_trades'])*100:.2f}%")

    if suspicious_samples:
        print(f"\n🔍 [AMOSTRAS SUSPEITAS]")
        df = pd.DataFrame(suspicious_samples)
        print(df.to_string())

if __name__ == "__main__":
    full_audit()
