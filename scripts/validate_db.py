import os
import sys

from sqlalchemy import create_engine, text
from sqlalchemy.orm import Session

from src.models.market import Market

db_url = os.getenv("DATABASE_URL")
if not db_url:
    print("[-] DATABASE_URL nao configurada no ambiente.")
    sys.exit(1)

engine = create_engine(db_url)


def test_db():
    print(f"[*] Iniciando Validacao do Banco de Dados: {db_url}")
    try:
        with engine.connect() as conn:
            res = conn.execute(text("SELECT 1")).scalar()
            print(f"[+] Conexao Fisicamente OK. SELECT 1 -> {res}")

            tables = conn.execute(text("SELECT table_name FROM information_schema.tables WHERE table_schema='public'")).fetchall()
            table_names = [t[0] for t in tables]
            print(f"[+] Tabelas publicas encontradas: {table_names}")

            if 'markets' not in table_names:
                print("[-] AVISO CRITICO: Tabela 'markets' nao encontrada. O autogenerate funcionou?")
                sys.exit(1)

        print("[*] Testando Operacao DML e Rollback real via ORM no Model Market...")
        with Session(engine) as session:
            try:
                # Cria mercado de teste
                test_market = Market(name="IGTR_VALIDATION_MARKET", code="VLDM")
                session.add(test_market)
                session.commit()
                print("[+] Escrita ORM OK.")

                # Le mercado
                read_market = session.query(Market).filter_by(code="VLDM").first()
                print(f"[+] Leitura ORM OK. Valor lido -> Market.name: {read_market.name}")

            except Exception as e:
                print(f"[-] Erro na camada ORM/DB: {e}")
                session.rollback()
                sys.exit(1)
            finally:
                # Limpeza
                session.query(Market).filter_by(code="VLDM").delete()
                session.commit()
                print("[+] Entidade de teste deletada. Ambiente estabilizado.")

    except Exception as e:
        print(f"[-] ERRO FATAL DE VALIDACAO: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_db()
