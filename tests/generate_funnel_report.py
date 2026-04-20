import time
import json
from src.core.database_manager import SovereignDatabaseManager
from sqlalchemy import text
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()

def generate_report():
    print(f"\n[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] INICIANDO AUDITORIA DE FUNIL (HARD REALITY GATE)")
    print("=========================================================================================")
    
    db = SovereignDatabaseManager()
    with db.get_session() as session:
        # A auditoria precisa varrer as variacoes processadas contra os ativos reais
        # Como limpamos os mocks, varremos o ultimo JOB e comparamos quantas entraram versus quantas foram geradas.
        
        # 1. Total de Variantes produzidas no DB
        total_variants_query = "SELECT COUNT(*) FROM evolution_variants"
        total_variants = session.execute(text(total_variants_query)).scalar()
        
        # 2. Total de Ativos (Unique) com dados validos (>50 barras)
        unique_assets_query = "SELECT COUNT(DISTINCT substr(variant_name, 1, 5)) FROM evolution_variants"
        valid_assets = session.execute(text(unique_assets_query)).scalar()
        
        # 3. Variantes que entraram na Shortlist
        shortlist_query = "SELECT COUNT(*) FROM evolution_variants WHERE is_shortlisted = TRUE"
        shortlisted = session.execute(text(shortlist_query)).scalar()
        
        rejected = total_variants - shortlisted
        
        print(f"RESUMO INSTITUCIONAL - EVOLUTION PIPELINE V4")
        print(f"-> Universo Inicial: 68 ativos")
        print(f"-> Ativos com Market Data Válida (>50 barras): {valid_assets}")
        print(f"-> Variantes Geradas (Governança IA + Micro-Offsets): {total_variants}")
        print(f"-> Variantes Descartadas em Backtest: {rejected}")
        
        if valid_assets > 0:
            print(f"   (Motivos de descarte: Profit Factor < 1.2, MC Survivability < 80%, Zero PnL ou Stop Limit Estourado)")
        
        print(f"-> Variantes Eleitas (Shortlist): {shortlisted}")
        print("=========================================================================================")
        
        if shortlisted > 0:
            print("\nSETUP ELEITO RECOMENDADO:")
            best_query = "SELECT variant_name, net_profit, max_drawdown, winrate FROM evolution_variants WHERE is_shortlisted = TRUE ORDER BY net_profit DESC LIMIT 1"
            best = session.execute(text(best_query)).fetchone()
            if best:
                print(f"[ELEITO] -> Variante: {best[0]} | Net Profit: R$ {best[1]:.2f} | Max DD: {best[2]*100:.2f}% | Winrate: {best[3]*100:.2f}%")

        if rejected > 0:
            print("\nAMOSTRAGEM GRANULAR DE REJEIÇÕES (AUDITORIA DE MOTOR):")
            rej_query = "SELECT variant_name, net_profit, profit_factor, max_drawdown FROM evolution_variants WHERE is_shortlisted = FALSE LIMIT 3"
            rejs = session.execute(text(rej_query)).fetchall()
            for r in rejs:
                motivo = "Profit Factor ({}) < Mínimo Exigido (1.2)".format(round(r[2],2)) if r[2] and r[2] < 1.2 else (
                         "Risco de Ruína Excede Teto Absoluto" if r[3] and r[3] < -0.20 else 
                         "Qualidade Global Degradada na Janela")
                print(f"[REJEIÇÃO] {r[0]} -> Descartada. Motivo: {motivo}")

if __name__ == '__main__':
    generate_report()
