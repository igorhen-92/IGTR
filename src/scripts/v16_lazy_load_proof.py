import os
import sys
import json
import asyncio

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from fastapi.testclient import TestClient
from src.dashboard.app import app

def run_proof():
    log_file = "v16_proof.log"
    with open(log_file, "w", encoding="utf-8") as out:
        def pr(text):
            out.write(text + "\\n")
            print(text.encode('utf-8', 'ignore').decode('utf-8'))
            
        pr("=" * 60)
        pr("🔬 [PROVA REAL] VALIDAÇÃO DA FRAGMENTAÇÃO LAZY LOAD V16")
        pr("=" * 60)
        
        with TestClient(app) as client:
            # 1. Prova da Rota Resumo (Payload Leve)
            pr("\\n[1] Chamando /api/v7/setups (Main Payload)...")
            res1 = client.get("/api/v7/setups")
            if res1.status_code != 200:
                pr("❌ Erro ao buscar setups")
                return
                
            data1 = res1.json().get("data", [])
            if not data1:
                pr("❌ Nenhum setup carregado.")
                return
                
            setup = data1[0]  # Pega o primeiro
            setup_id = setup.get("id")
            net_profit_brl = setup.get("net_profit_brl")
            
            pr(f"✅ Setup Selecionado: {setup_id}")
            pr(f"✅ Trades no Payload? {'Sim' if 'trades_list' in setup else 'Não (Fragmentação Atendida!)'}")
            pr(f"✅ Flag has_trades_physical: {setup.get('has_trades_physical')}")
            pr(f"✅ Contagem Prometida: {setup.get('trade_count')} trades")
            pr(f"✅ Lucro Reportado (net_profit_brl): R$ {net_profit_brl:.2f}")

            # 2. Prova de Paginação da Rota de Trades
            pr(f"\\n[2] Chamando /api/v7/setups/{setup_id}/trades (Page 1: limit=5)...")
            res2_p1 = client.get(f"/api/v7/setups/{setup_id}/trades?skip=0&limit=5")
            data2_p1 = res2_p1.json()
            pr(f"✅ Page 1 retornou {len(data2_p1['data'])} trades.")
            for idx, t in enumerate(data2_p1['data']):
                pr(f"   -> Trade {idx+1}: Ticket #{t['ticket']} | PNL: R$ {t['pnl_brl']:.2f}")

            pr(f"\\n[3] Chamando /api/v7/setups/{setup_id}/trades (Page 2: skip=5, limit=5)...")
            res2_p2 = client.get(f"/api/v7/setups/{setup_id}/trades?skip=5&limit=5")
            data2_p2 = res2_p2.json()
            pr(f"✅ Page 2 retornou {len(data2_p2['data'])} trades.")
            for idx, t in enumerate(data2_p2['data']):
                pr(f"   -> Trade {idx+6}: Ticket #{t['ticket']} | PNL: R$ {t['pnl_brl']:.2f}")
                
            # 3. Prova de Consistência Matemática Absoluta
            pr(f"\\n[4] Extraindo todos os trades ({setup.get('trade_count')}) para Soma de Consistência...")
            res_all = client.get(f"/api/v7/setups/{setup_id}/trades?skip=0&limit=99999")
            all_trades = res_all.json().get("data", [])
            pr(f"✅ Extraídos {len(all_trades)} trades físicos.")
            
            soma_manual = sum(t.get("pnl_brl", 0.0) for t in all_trades)
            
            diff = abs(soma_manual - net_profit_brl)
            pr(f"\\n[RESULTADO DA AUDITORIA] ==================================")
            pr(f"Lucro Main Endpoint     : R$ {net_profit_brl:.2f}")
            pr(f"Soma Manual (Trades)    : R$ {soma_manual:.2f}")
            pr(f"Diferença Absoluta      : R$ {diff:.2f}")
            
            if diff <= 0.05:
                pr("✅ 100% CONSISTENTE. Nenhuma perda semântica detectada.")
            else:
                pr("❌ INCONSISTÊNCIA DETECTADA!")
            
if __name__ == "__main__":
    from src.dashboard.app import APP_STATE
    APP_STATE["status"] = "OK"  
    run_proof()
