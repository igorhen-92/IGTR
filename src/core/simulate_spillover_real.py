import os
# Forçamos bypass local permitindo SQLite pra auditar a transação de banco sem crash de PG URL Vazia
os.environ["ALLOW_QA_SQLITE"] = "1"

from src.core.database_manager import SovereignDatabaseManager, ReserveFunds, Base
from src.core.allocation_engine import AllocationEngine
from colorama import init, Fore

init(autoreset=True)

def demonstrate_real_spillover():
    print(f"{Fore.CYAN}--- ORM QA AUDIT: REAL DB SPILLOVER SIMULATION ---{Fore.RESET}")
    db_manager = SovereignDatabaseManager()
    
    # Prepara schema pra poder injetar no DB SQLite temporario (apenas a tabela testada)
    ReserveFunds.__table__.schema = None
    ReserveFunds.__table__.create(db_manager.engine, checkfirst=True)
    
    # Limpa tabela se houver execuções passadas no sqlite temp
    with db_manager.get_session() as ds:
        ds.query(ReserveFunds).delete()
        ds.commit()

    engine = AllocationEngine(db_manager=db_manager)

    # 1. Mockamos um Asset com um trade monstruoso de alvo
    # Custo Entrada: R$ 10.00 / Alvo: R$ 100.00 (Ganho absurdo de 10x num lote para forçar tail profit)
    signals = [{
        "asset": "TAIL11",
        "entry_price": 10.0,
        "stop_price": 9.0,
        "target_price": 100.0,
        "quality_score": 99.0,
        "setup_id": "SETUP_V15_AUDIT"
    }]
    
    print("Injetando Asset TAIL11 com Alvo de R$ 100.0 (10x Profit) no AllocationEngine verdadeiro.")
    allocated = engine.calculate_allocation(signals, {})
    
    if len(allocated) > 0:
        result = allocated[0]
        spillover_val = result.get('spillover_fundos_reservados', 0)
        proj_profit = result.get('ganho_potencial_estimado_real', 0)
        
        print(f"\nResultados Nativos da Allocation Engine:")
        print(f"Ganho Nominal Retido na Ativa: R$ {proj_profit:.2f}")
        print(f"Montante Excedente Direcionado pro Spillover: R$ {spillover_val:.2f}")
        
        # 2. Provamos que foi parar no DB Real
        session = db_manager.get_session()
        reserves = session.query(ReserveFunds).all()
        
        if len(reserves) == 1:
            rf = reserves[0]
            print(f"\n{Fore.GREEN}[PASSED] PROVA DE SOBERANIA DB V15:{Fore.RESET}")
            print(f" -> O banco de dados interceptou com sucesso a ORM.")
            print(f" -> ID: {rf.id} | Decision: {rf.decision_id}")
            print(f" -> Motivo Gravado: {rf.reason}")
            print(f" -> Montante Escoado pra Mesa Cega: R$ {rf.spillover_amount:.2f}")
            print(f" -> Timestamp: {rf.timestamp}")
        else:
            print(f"{Fore.RED}[FAILED] Engine falhou ao registrar na ORM ou array ReserveFunds está vazio.{Fore.RESET}")
        
    else:
         print("Engine rejeitou setup.")

if __name__ == "__main__":
    demonstrate_real_spillover()
