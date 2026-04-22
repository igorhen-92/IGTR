import sys, os, json
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))
from dotenv import load_dotenv
load_dotenv(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../infra/Config/.env')))

from src.core.database_manager import SovereignDatabaseManager
from src.models.setups import Base, Setup, SetupVersion

def seed_setups():
    db = SovereignDatabaseManager()
    
    with db.get_session() as session:
        # TENTAR CRIAR TABELAS NOVAS MANIPULANDO IGNORANDO ERROS
        from sqlalchemy import text
        tbls = [
            """CREATE TABLE IF NOT EXISTS quant.evolution_mutations (id SERIAL PRIMARY KEY, hypothesis_id INT, field_mutated VARCHAR(100), value_before VARCHAR(500), value_after VARCHAR(500), rationale VARCHAR(1000), created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(), updated_at TIMESTAMP WITH TIME ZONE);""",
            """CREATE TABLE IF NOT EXISTS quant.evolution_variant_reviews (id SERIAL PRIMARY KEY, variant_id INT, review_notes VARCHAR(2000), reviewer_type VARCHAR(50), verdict VARCHAR(50), created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(), updated_at TIMESTAMP WITH TIME ZONE);""",
            """CREATE TABLE IF NOT EXISTS quant.evolution_metric_deltas (id SERIAL PRIMARY KEY, variant_id INT, metric_name VARCHAR(100), baseline_value FLOAT, variant_value FLOAT, delta_pct FLOAT, created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(), updated_at TIMESTAMP WITH TIME ZONE);""",
            """CREATE TABLE IF NOT EXISTS quant.evolution_rejections (id SERIAL PRIMARY KEY, variant_id INT, rejection_stage VARCHAR(50), rejection_reason VARCHAR(2000), hard_limit_breached VARCHAR(100), created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(), updated_at TIMESTAMP WITH TIME ZONE);""",
            """CREATE TABLE IF NOT EXISTS quant.evolution_promotions (id SERIAL PRIMARY KEY, variant_id INT, promoted_to_setup_id INT, promotion_snapshot JSON, promoted_by VARCHAR(100), created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(), updated_at TIMESTAMP WITH TIME ZONE);"""
        ]
        for t in tbls:
            try:
                session.execute(text(t))
                session.commit()
            except Exception as e:
                session.rollback()
                print(f"Erro tabelas evolucao: {e}")
        
        # ADD METADATA COLUMNS IF MISSING
        cols = [
            "ALTER TABLE quant.setup_versions ADD COLUMN owner VARCHAR(100);",
            "ALTER TABLE quant.setup_versions ADD COLUMN entry_logic VARCHAR(1000);",
            "ALTER TABLE quant.setup_versions ADD COLUMN exit_logic VARCHAR(1000);",
            "ALTER TABLE quant.setup_versions ADD COLUMN maintenance_logic VARCHAR(1000);",
            "ALTER TABLE quant.setup_versions ADD COLUMN target_regimes VARCHAR(500);",
            "ALTER TABLE quant.setup_versions ADD COLUMN forbidden_regimes VARCHAR(500);",
            "ALTER TABLE quant.setup_versions ADD COLUMN identified_risks VARCHAR(1000);",
            "ALTER TABLE quant.setup_versions ADD COLUMN libraries_used_json JSON;",
            "ALTER TABLE quant.setup_versions ADD COLUMN execution_order VARCHAR(200);"
        ]
        for c in cols:
            try:
                session.execute(text(c))
                session.commit()
            except Exception as e:
                session.rollback()

        # 1. SWING WIN
        s1 = session.query(Setup).filter_by(setup_code="WIN_SWING_CORE").first()
        if not s1:
            s1 = Setup(setup_code="WIN_SWING_CORE", nome="Mini Índice Swing Trend", tipo="TREND", objetivo="Capturar gaps e pernadas direcionais > 2 dias")
            session.add(s1)
            session.commit()
            
        sv1 = session.query(SetupVersion).filter_by(setup_id=s1.id, version="v1.0").first()
        if not sv1:
            sv1 = SetupVersion(
                setup_id=s1.id, version="v1.0", status="PROD", execution_mode="FULL_AUTO", default_interval="1d",
                owner="Diretoria Quantitativa Algorítmica",
                entry_logic="Ruptura de máxima dos 2 dias anteriores filtrado por Média Móvel Exponencial 21 ascendente.",
                exit_logic="Stop Móvel pelo fundo dos últimos 2 dias.",
                maintenance_logic="Realocar stop diariamente às 17h50.",
                target_regimes="Alta volatilidade e spread dilatado em Bull Markets.",
                forbidden_regimes="VIX em lateralização e fuso horário de payroll.",
                identified_risks="Overnight Gaps contra a posição acima de 1500 pontos.",
                libraries_used_json={"pandas": "1.5.3", "ta-lib": "0.4.24"},
                execution_order="ENTRY -> UPDATE_STOP -> CANCEL_IF_VIX_SPIKE"
            )
            session.add(sv1)
        
        # 2. DAYTRADE WDO
        s2 = session.query(Setup).filter_by(setup_code="WDO_DT_REVERSION").first()
        if not s2:
            s2 = Setup(setup_code="WDO_DT_REVERSION", nome="Mini Dólar Reversão Ponderada (VWAP)", tipo="MEAN_REVERSION", objetivo="Shorting/Going Long em afastamentos de >2% da VWAP")
            session.add(s2)
            session.commit()
            
        sv2 = session.query(SetupVersion).filter_by(setup_id=s2.id, version="v2.1").first()
        if not sv2:
            sv2 = SetupVersion(
                setup_id=s2.id, version="v2.1", status="PROD", execution_mode="SHADOW", default_interval="5m",
                owner="Célula HFT & Câmbio",
                entry_logic="Distância do Last para a VWAP Diária maior que 25 pontos acompanhado de delta volume vendedor exaurido.",
                exit_logic="Retorno ao miolo da VWAP (banda central).",
                maintenance_logic="Trailing stop curitíssimo de 4 pontos no ganho.",
                target_regimes="Mercado range-bound ou correção intradia profunda.",
                forbidden_regimes="Roll-over de contrato, Payroll às 09h30, Fomc.",
                identified_risks="Flash crashes que limpam a liquidez do book anulando stops de proteção.",
                libraries_used_json={"vectorbt": "0.24.4", "numba": "0.57.1"},
                execution_order="CHECK_LIQUIDITY -> COMPUTE_VWAP_DISTANCE -> ENTER_LIMIT_ORDER"
            )
            session.add(sv2)
            
        # 3. POSITION VALE3
        s3 = session.query(Setup).filter_by(setup_code="VALE3_POS_ALFA").first()
        if not s3:
            s3 = Setup(setup_code="VALE3_POS_ALFA", nome="Alfa Vale Co-Integração", tipo="ALFA", objetivo="Operar fator de valor associado a minério e juros na ponta comprada long prazo")
            session.add(s3)
            session.commit()
            
        sv3 = session.query(SetupVersion).filter_by(setup_id=s3.id, version="v1.2").first()
        if not sv3:
            sv3 = SetupVersion(
                setup_id=s3.id, version="v1.2", status="LAB", execution_mode="BACKTEST", default_interval="1w",
                owner="Mesa de Equities Position",
                entry_logic="Z-Score de Co-integração entre VALE3 e Benchmark < -2.0, e Fluxo Estrangeiro Líquido positivo 3 dias seguidos.",
                exit_logic="Reversão de Z-Score a +0.5 ou stop loss fixo de 8%.",
                maintenance_logic="Verificação unicamente no fechamento semanal.",
                target_regimes="Retração Macro sem deterioração nos lucros fundamentalistas.",
                forbidden_regimes="Notices de rompimento de barragens ou crises institucionais agudas.",
                identified_risks="Riscos de Causa Não Listada Sistêmica (Cisnes Negros políticos).",
                libraries_used_json={"statsmodels": "0.14.0", "pyfolio": "0.9.2"},
                execution_order="INGEST_TICKERS -> CALC_RS_ZSCORE -> COMITEE_APPROVAL -> BATCH_ENTRY"
            )
            session.add(sv3)
            
        session.commit()
        print("SEED REALIZADO COM SUCESSO: (3 Setups Físicos em BD).")

if __name__ == "__main__":
    seed_setups()
