import json
import os
import shutil

SETUPS_PATH = 'src/dashboard/data/hml/setups_prod.json'
BACKUP_PATH = 'src/dashboard/data/hml/setups_prod_CORRUPTED_BACKUP.json'
FIXED_PATH = 'src/dashboard/data/hml/setups_prod.json'

def fix_notional():
    print("🔧 Iniciando Reconciliação de Nocional (Price / Qty)...")
    
    # 1. Restaurar do backup do arquivo corrompido (se existir)
    if os.path.exists(BACKUP_PATH):
        print(f"🔄 Restaurando dados originais do backup: {BACKUP_PATH}")
        shutil.copy2(BACKUP_PATH, SETUPS_PATH)
    else:
        print("⚠️ Backup não encontrado. Trabalhando no arquivo atual.")

    with open(SETUPS_PATH, 'r', encoding='utf-8') as f:
        setups = json.load(f)

    total_fixed = 0
    total_ignored = 0

    for setup in setups:
        trades = setup.get('trades_list', [])
        for trade in trades:
            price = trade.get('entry_price')
            exit_price = trade.get('exit_price')
            qty = trade.get('quantity', 0)
            
            # Só aplicamos a correção se Quantity > 1 e o preço parecer um Nocional (> 50 usualmente 
            # para ativos de R$ 10-40, ou se o ratio com o mercado for absurdo).
            # Para simplificar: se (Price / Qty) resultar em algo razoável e Price for alto.
            if qty > 1:
                # Teste PETR4: 563 / 15 = 37.5. (Ok)
                # Teste ITUB4: 827965 / 19587 = 42.2. (Ok)
                # Teste B3SA3: 14.9 / 1006 = 0.01. (Aqui NÃO aplica, 14.9 já é o preço).
                
                # Regra: Se dividir pelo Qty resultar em um preço > 2.0 (mínimo de penny stock razoável) 
                # E o preço original for > 50 (limite arbitrário para suspeita de nocional em B3)
                if (price / qty) >= 1.0 and price > 60.0:
                    trade['entry_price'] = round(price / qty, 4)
                    trade['exit_price'] = round(exit_price / qty, 4)
                    total_fixed += 1
                else:
                    total_ignored += 1
            else:
                total_ignored += 1

    # Salvar arquivo corrigido
    with open(FIXED_PATH, 'w', encoding='utf-8') as f:
        json.dump(setups, f, indent=4, ensure_ascii=False)

    print(f"\n✅ Reconciliação Concluída!")
    print(f"- Trades Corrigidos (Nocional -> Unitário): {total_fixed}")
    print(f"- Trades Mantidos (Provavelmente já íntegros): {total_ignored}")
    print(f"Arquivo salvo em: {FIXED_PATH}")

if __name__ == "__main__":
    fix_notional()
