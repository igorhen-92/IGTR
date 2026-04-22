import os
import sys
import time
import subprocess
import signal
from datetime import datetime, timezone, timedelta
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from src.core.database_manager import SovereignDatabaseManager

def get_brt_now():
    """Retorna datetime no fuso de Brasília (UTC-3)."""
    return datetime.now(timezone.utc) - timedelta(hours=3)

def generate_final_report():
    print("\n[SUPERVISOR] === GERANDO RELATÓRIO DO SWING TRADE B3 CURTO ===", flush=True)
    db = SovereignDatabaseManager()
    
    with db.get_session() as session:
        # Busca a melhor variante processada
        row = session.execute(text("""
            SELECT sv.variant_name, sv.net_profit, sv.winrate, sv.sharpe, sv.max_drawdown, sv.parameters_json, h.proposed_mutation
            FROM quant.evolution_variants sv
            LEFT JOIN quant.evolution_hypotheses h ON h.variant_id = sv.id
            WHERE parameters_json->>'asset' IN ('WIN_SWING_CORE', 'B3SA3', 'BOVA11')
               OR sv.variant_name ILIKE '%WIN_SWING_CORE%'
               OR sv.variant_name ILIKE '%B3SA3%'
            ORDER BY sv.net_profit DESC LIMIT 1
        """)).fetchone()
        
        report_path = os.path.join(os.path.dirname(__file__), '..', '..', 'INDICACAO_PRODUTO_SWING.md')
        report_path = os.path.abspath(report_path)
        
        with open(report_path, "w", encoding="utf-8") as f:
            f.write("# Relatório de Indicação do Produto: Swing Trade B3 Curto (WIN/B3SA3)\n\n")
            f.write("A rodada de Evolução Ininterrupta do Agente IA encontrou, dentre as mutações propostas pelo LLM cruzado com a Base D+1, a seguinte variante campeã para operar no mercado Swing:\n\n")
            if row:
                f.write(f"### Arquitetura Mutada: `{row[0]}`\n")
                f.write(f"- **Winrate Final Validado:** {row[2]*100:.2f}%\n")
                f.write(f"- **Net Profit Absoluto (R$):** R$ {row[1]:.2f}\n")
                f.write(f"- **Sharpe Ratio:** {row[3]:.2f}\n")
                f.write(f"- **Max Drawdown:** {row[4]:.2f}%\n")
                mutation = row[6] if row[6] else "Nenhuma mutação severa apontada pela IA (Matriz Limpa)"
                f.write(f"- **Mutação D+1 Acionada:** *{mutation}*\n\n")
            else:
                f.write("Nenhuma variante encontrada ou o setup atual já estava em estado Maximum PnL Limit e não sofreu degradação testável nesta madrugada.\n")
                
            f.write("> Este relatório foi autogerado pelo **Continuous IA Supervisor** via pipeline OOS.\n")
            
        print(f"[SUPERVISOR] Relatório de Indicação salvo em: {report_path}", flush=True)

def main_supervisor_loop():
    print("[SUPERVISOR] INICIANDO AGENTE IA DE MONITORAMENTO DE HPC...", flush=True)
    target_stop_time = "07:00:00"
    
    script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'real_hpc_evolution.py'))
    
    rodadas = 0
    # Roda indefinidamente até cruzar as 07h da manhã de Brasilia
    while True:
        now_brt = get_brt_now()
        current_time_str = now_brt.strftime("%H:%M:%S")
        
        print(f"\n[SUPERVISOR] Hora Atual BRT: {current_time_str}. Target Break: {target_stop_time}")
        
        # Verifica Break Time. (Se estiver entre 07:00:00 e 10:00:00 assumimos que terminou a madrugada)
        if "07:00:00" <= current_time_str <= "10:00:00":
            print("[SUPERVISOR] TARGET ALCANÇADO: Início do pregão B3 aproximando-se. Matando filas de Backtest...")
            break
            
        rodadas += 1
        print(f"[SUPERVISOR] Disparando Rodada de Evolução #{rodadas} via subprocess isolation...")
        
        cmd = [sys.executable, script_path]
        try:
            # Roda o Evolution bloqueando mas permitindo stdout dinâmico
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
            for line in process.stdout:
                print(f"[HPC-PROCESS] {line}", end="")
                
            process.wait()
            
            if process.returncode != 0:
                print(f"\n[SUPERVISOR ALERT] Processo caiu ou foi travado abortou com exit code = {process.returncode}!")
                print("[SUPERVISOR ALERT] IA-Agente auto-recuperando (Render Auto-Adjust). Aguardando 10s cooldown...")
                time.sleep(10)
                continue
            
        except KeyboardInterrupt:
            print("[SUPERVISOR] Interrompido pelo Usuário.")
            process.terminate()
            break
        except Exception as e:
            print(f"[SUPERVISOR CRITICAL] Erro Inesperado: {e}. Auto-recuperando em 15s...")
            time.sleep(15)
            continue
            
    # Ao quebrar o loop:
    print("[SUPERVISOR] Loop Extinto com Sucesso. Encapsulando Extração do Setup alvo OOS...")
    generate_final_report()
    print("[SUPERVISOR] FINALIZADO. ESPELHAMENTO CESSADO.")

if __name__ == "__main__":
    main_supervisor_loop()
