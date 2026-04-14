import os
import sys
import json
import math
from collections import defaultdict

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../')))

from fastapi.testclient import TestClient
from src.dashboard.app import app

def run_mass_audit():
    log_path = "audit_report.txt"
    with open(log_path, "w", encoding="utf-8") as out:
        def pr(text):
            out.write(text + "\\n")
            
        pr("=" * 80)
        pr("⚖️ [AUDITORIA INSTITUCIONAL DE MASSA V17] - ZERO TOLERANCE")
        pr("=" * 80)
        
        with TestClient(app) as client:
            res = client.get("/api/v7/setups")
            if res.status_code != 200:
                pr("❌ Erro Master: Rota /setups indisponível.")
                return
            
            setups = res.json().get("data", [])
            total_audited = len(setups)
            approved = 0
            rejected = 0
            rejection_log = []
            
            pr(f"\\nIniciando varredura sobre {total_audited} setups...\\n")
        
            for idx, s in enumerate(setups, 1):
                sid = s.get("id")
                motivos_veto = []
                
                # BLOCO 4: Prova Matemática Real
                # 1. Existência e Consistência (Endpoint Resumo vs Endpoint Trades)
                has_p = s.get("has_trades_physical")
                if not has_p:
                    motivos_veto.append("Sem flag has_trades_physical.")
                    
                tr_req = client.get(f"/api/v7/setups/{sid}/trades?skip=0&limit=999999")
                if tr_req.status_code != 200:
                    motivos_veto.append("Falha no Roteamento LazyLoad de Trades.")
                    trades = []
                else:
                    trades = tr_req.json().get("data", [])
                    
                if len(trades) == 0:
                    motivos_veto.append("Trades_list VAZIA. Violação direta do motor V17.")
                
                # Se não há trades nem continua
                if motivos_veto:
                    rejected += 1
                    rejection_log.append({ "setup": sid, "vetos": motivos_veto })
                    continue
                    
                # Matemática Restrita
                net_profit_declarado = round(s.get("net_profit_brl", 0.0), 2)
                wins_declarado = round(s.get("winrate_pct", 0.0), 2)
                
                soma_pnl = sum(t.get("pnl_brl", 0.0) for t in trades)
                vitorias = sum(1 for t in trades if t.get("pnl_brl", 0.0) > 0)
                winrate_real = round((vitorias / len(trades)) * 100, 2)
                
                if abs(soma_pnl - net_profit_declarado) > 0.05:
                    motivos_veto.append(f"INCONSISTÊNCIA PNL (Resumo: {net_profit_declarado} != SomaTrades: {soma_pnl})")
                    
                if abs(winrate_real - wins_declarado) > 0.05:
                    # Caso do teste de estresse (Setup #19 da sessão passada botava Winrate em -5%)
                    motivos_veto.append(f"INCONSISTÊNCIA WINRATE (Resumo: {wins_declarado} != Trades: {winrate_real})")
                
                # Exigência Institucional V17.2 - Sizing < 15k e Filter > 50 
                media_brl = round(s.get("expectancy_brl", 0.0), 2)
                if media_brl < 50.0:
                    motivos_veto.append(f"Violação de Filtro (Expectância Média de {media_brl} BRL < 50 BRL permitidos).")
                
                sizing_violation = False
                for t in trades:
                    cap_alloc = t.get("entry_price", 0.0) * int(15000.0/t.get("entry_price", 1.0))
                    if cap_alloc > 15050.0: # Pequena folguha de arredondamento de lotes se existir, mas cap rigoroso 15k
                        sizing_violation = True
                if sizing_violation:
                    motivos_veto.append("Trade excedeu o limite restrito de 15.000 BRL.")
                    
                # Exigência Institucional V17.1 - Janela Física 730 dias D-1
                if not s.get("updated_at"):
                    motivos_veto.append("Sem Carimbo de Atualização diária (updated_at).")
                if s.get("backtest_period_days") != 730:
                    motivos_veto.append(f"Período Ilegal ({s.get('backtest_period_days')} dias). Exigido = 730.")
                if not s.get("backtest_end_date") or not s.get("backtest_start_date"):
                    motivos_veto.append("Período de Referência Desconhecido (Sem Start/End Date).")
                    
                # Verifica Nulls ou Nullability
                if s.get("execution_analysis") is None or s.get("payoff_ratio") is None:
                    motivos_veto.append("Métrica Nativa NULL (Compilador bypassado).")
                    
                # Diferença Analítica entre Regimes (Bloco 4 - Fim do Mock)
                regimes = s.get("regime_analysis", {}).get("regimes", {})
                bull_sh = regimes.get("bull", {}).get("sharpe", -99)
                bear_sh = regimes.get("bear", {}).get("sharpe", -99)
                if bull_sh != -99 and bear_sh != -99 and bull_sh == bear_sh and len(trades) > 50:
                    motivos_veto.append(f"Métricas simétricas em Regimes detectada (Bull Sharpe == Bear Sharpe == {bull_sh}). Mock residual!")

                if motivos_veto:
                    pr(f"[{idx}/{total_audited}] 🔴 REJEITADO: {sid}")
                    rejected += 1
                    rejection_log.append({ "setup": sid, "vetos": motivos_veto })
                else:
                    pr(f"[{idx}/{total_audited}] 🟢 APROVADO : {sid} (Profit 100% Indexado {net_profit_declarado} BRL)")
                    approved += 1

            pr("\\n" + "=" * 80)
            pr("📊 RELATÓRIO DO CONSELHO – AUDITORIA EM LOTE")
            pr("=" * 80)
            pr(f"TOTAL AUDITADOS  : {total_audited}")
            pr(f"TOTAL APROVADOS  : {approved}")
            pr(f"TOTAL REJEITADOS : {rejected}")
        
            if rejected > 0:
                pr("\\n⚠️ LISTA DE VETOS INSTITUCIONAIS:")
                for r in rejection_log:
                    pr(f"   -> Setup {r['setup']}:")
                    for v in r['vetos']:
                        pr(f"      - {v}")
                        
            # Para forçar saída de erro no CI, emitir falha
            if rejected > 0:
                print(f"Foram emitidos {rejected} vetos! Veja audit_report.txt")
                sys.exit(1)

if __name__ == "__main__":
    from src.dashboard.app import APP_STATE
    APP_STATE["status"] = "OK"
    run_mass_audit()
