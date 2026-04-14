import h5py
import pandas as pd
import json
import os

H5_PATH = 'src/dashboard/data/hml/market_ticks_base_2Y.hdf5'
SETUPS_PATH = 'src/dashboard/data/hml/setups_prod.json'
BACKUP_PATH = 'src/dashboard/data/hml/setups_prod_CORRUPTED_BACKUP.json'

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

def purge_corrupted_trades():
    print("🧹 Iniciando Sanitização Seletiva (Purge) de Trades...")
    
    if not os.path.exists(SETUPS_PATH):
        print("❌ setups_prod.json não encontrado.")
        return

    # 1. Backup do arquivo corrompido
    import shutil
    shutil.copy2(SETUPS_PATH, BACKUP_PATH)
    print(f"💾 Backup de segurança criado em: {BACKUP_PATH}")

    with open(SETUPS_PATH, 'r', encoding='utf-8') as f:
        setups = json.load(f)

    sanitized_setups = []
    total_removed = 0
    total_preserved = 0

    # Cache de DataFrames de mercado para performance
    market_cache = {}

    for setup in setups:
        asset = setup.get('asset')
        if asset not in market_cache:
            market_cache[asset] = load_market_data(asset)
        
        df_market = market_cache[asset]
        if df_market is None:
            # Se não houver dados de mercado, somos conservadores e mantemos o setup 
            # mas podemos marcar para revisão. Por agora, mantemos a trades_list original.
            sanitized_setups.append(setup)
            continue

        raw_trades = setup.get('trades_list', [])
        clean_trades = []

        for trade in raw_trades:
            entry_time = pd.to_datetime(trade['entry_time'])
            entry_price = trade['entry_price']
            
            # Localizar candle mais próximo (margem de 1h)
            mask = (df_market['timestamp'] >= entry_time - pd.Timedelta(hours=1)) & \
                   (df_market['timestamp'] <= entry_time + pd.Timedelta(hours=1))
            relevant_data = df_market.loc[mask]

            if relevant_data.empty:
                # Sem dados de mercado para este timestamp, mantemos por precaução? 
                # Não, para garantir 100% de integridade conforme plano, se não houver prova física, removemos.
                total_removed += 1
                continue

            # Candle exato ou mais próximo
            candle = relevant_data.iloc[(relevant_data['timestamp'] - entry_time).abs().argsort()[:1]]
            low = candle['low'].values[0]
            high = candle['high'].values[0]

            # Critério de Integridade: Preço dentro de +/- 20% do candle (generoso mas seguro contra scaling de 15x-19000x)
            margin = 0.2
            if (low * (1-margin)) <= entry_price <= (high * (1+margin)):
                clean_trades.append(trade)
                total_preserved += 1
            else:
                total_removed += 1

        # Atualiza o setup apenas com os trades limpos
        if clean_trades:
            new_setup = setup.copy()
            new_setup['trades_list'] = clean_trades
            sanitized_setups.append(new_setup)
        else:
            # Se o setup ficou sem trades, removemos o setup inteiro ou mantemos vazio?
            # Mantemos o setup vazio para não quebrar IDs de referência no dashboard.
            new_setup = setup.copy()
            new_setup['trades_list'] = []
            sanitized_setups.append(new_setup)

    # Salvar arquivo sanitizado
    with open(SETUPS_PATH, 'w', encoding='utf-8') as f:
        json.dump(sanitized_setups, f, indent=4, ensure_ascii=False)

    print(f"\n✨ Sanitização Concluída!")
    print(f"- Trades Removidos (Corrompidos): {total_removed}")
    print(f"- Trades Preservados (Íntegros): {total_preserved}")
    print(f"- Percentual de Limpeza: {(total_removed / (total_removed + total_preserved)) * 100:.2f}%")
    print(f"Arquivo sobrescrito: {SETUPS_PATH}")

if __name__ == "__main__":
    purge_corrupted_trades()
