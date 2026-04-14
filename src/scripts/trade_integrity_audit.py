import h5py
import pandas as pd
import json
import os
import numpy as np

class NpEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, np.integer):
            return int(obj)
        if isinstance(obj, np.floating):
            return float(obj)
        if isinstance(obj, np.ndarray):
            return obj.tolist()
        return super(NpEncoder, self).default(obj)

# Configurações de Caminho
H5_PATH = 'src/dashboard/data/hml/market_ticks_base_2Y.hdf5'
SETUPS_PATH = 'src/dashboard/data/hml/setups_prod.json'
REPORT_PATH = 'evidence/audit_trade_integrity_report.json'

def load_market_data(ticker):
    """Carrega dados OHLC do HDF5 para um DataFrame."""
    if not os.path.exists(H5_PATH):
        return None
    with h5py.File(H5_PATH, 'r') as f:
        if ticker in f:
            data = f[ticker][:]
            df = pd.DataFrame(data)
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='s')
            return df
    return None

def audit_trades():
    print("🚀 Iniciando Auditoria de Integridade de Trades (JSON vs HDF5)...")
    
    if not os.path.exists(SETUPS_PATH):
        print("❌ setups_prod.json não encontrado.")
        return

    with open(SETUPS_PATH, 'r', encoding='utf-8') as f:
        setups = json.load(f)

    audit_results = {
        "summary": {
            "total_setups": len(setups),
            "total_trades": 0,
            "valid_trades": 0,
            "invalid_trades": 0,
            "missing_data_trades": 0
        },
        "discrepancies": []
    }

    # Ativos prioritários (Top 5)
    priority_assets = ['PETR4', 'VALE3', 'BBAS3', 'ITUB4', 'BBDC4']
    
    for setup in setups:
        asset = setup.get('asset')
        if asset not in priority_assets:
            continue

        print(f"📦 Auditando Setup: {setup['id']} ({asset})")
        df_market = load_market_data(asset)
        
        if df_market is None:
            print(f"⚠️ Dados de mercado ausentes para {asset}")
            continue

        trades = setup.get('trades_list', [])
        audit_results["summary"]["total_trades"] += len(trades)

        for trade in trades:
            entry_time = pd.to_datetime(trade['entry_time'])
            exit_time = pd.to_datetime(trade['exit_time'])
            entry_price = trade['entry_price']
            exit_price = trade['exit_price']
            
            # Encontrar candles correspondentes
            # Nota: Trades podem ser intra-candle ou coincidir com abertura/fechamento.
            # Vamos buscar o candle mais próximo ou que contém o timestamp.
            
            # Filtrar dados no range do trade (com uma margem pequena)
            mask = (df_market['timestamp'] >= entry_time - pd.Timedelta(seconds=3600)) & \
                   (df_market['timestamp'] <= exit_time + pd.Timedelta(seconds=3600))
            relevant_data = df_market.loc[mask]

            if relevant_data.empty:
                audit_results["summary"]["missing_data_trades"] += 1
                continue

            # Localizar entry candle exato ou mais próximo
            entry_candle = relevant_data.iloc[(relevant_data['timestamp'] - entry_time).abs().argsort()[:1]]
            exit_candle = relevant_data.iloc[(relevant_data['timestamp'] - exit_time).abs().argsort()[:1]]

            # Validação de Preço de Entrada (deve estar dentro do H-L do candle de entrada)
            entry_valid = entry_candle['low'].values[0] <= entry_price <= entry_candle['high'].values[0]
            
            # Validação de Preço de Saída
            exit_valid = exit_candle['low'].values[0] <= exit_price <= exit_candle['high'].values[0]

            if entry_valid and exit_valid:
                audit_results["summary"]["valid_trades"] += 1
            else:
                audit_results["summary"]["invalid_trades"] += 1
                audit_results["discrepancies"].append({
                    "setup_id": setup['id'],
                    "ticket": trade.get('ticket'),
                    "entry_time": str(entry_time),
                    "entry_price": entry_price,
                    "entry_candle_range": (entry_candle['low'].values[0], entry_candle['high'].values[0]),
                    "exit_time": str(exit_time),
                    "exit_price": exit_price,
                    "exit_candle_range": (exit_candle['low'].values[0], exit_candle['high'].values[0]),
                    "reason": "Price out of market range"
                })

    # Salvar relatório
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    with open(REPORT_PATH, 'w', encoding='utf-8') as rf:
        json.dump(audit_results, rf, indent=4, cls=NpEncoder)

    print(f"\n📊 Auditoria Concluída!")
    print(f"- Total Trades Auditados: {audit_results['summary']['total_trades']}")
    print(f"- Válidos: {audit_results['summary']['valid_trades']}")
    print(f"- Inválidos: {audit_results['summary']['invalid_trades']}")
    print(f"Relatório gerado em: {REPORT_PATH}")

if __name__ == "__main__":
    audit_trades()
