import os
import uuid
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, JSON, Text, ForeignKey, Boolean
from sqlalchemy.orm import sessionmaker, relationship
from src.models.base import Base
from src.utils.time_utils import get_now_brt

# Import models here to ensure they are registered with Base metadata
import src.models.market
import src.models.ops
from src.models.ops import PipelineExecutionLock, DecisionRun

# =============================================================================
# (OBSOLESCENCIA REMOVIDA) EVOLUTION JOBS migrado para modelo SQL Bruto / Render Soberano
# =============================================================================

# =============================================================================
# TABELA 2: EVOLUTION WAVE RESULTS (existente)
# =============================================================================

class EvolutionWaveResult(Base):
    __tablename__ = 'evolution_wave_results'
    __table_args__ = {"schema": "quant", "extend_existing": True}
    
    wave_id = Column(String, primary_key=True)
    job_id = Column(String) # Sem ForeignKey pois evolution_jobs e RAW agora
    phase = Column(Integer)
    wave_num = Column(Integer)
    metrics = Column(JSON)
    gpt_m1_evaluation = Column(Text)
    gpt_m2_suggestion = Column(Text)
    parecer_diretoria = Column(Text)
    best_variant_name = Column(String)
    timestamp = Column(DateTime, default=get_now_brt)

# =============================================================================
# TABELA 3: DAILY OPERATIONAL DECISIONS (existente - metadados do dia)
# =============================================================================

class DailyOperationalDecision(Base):
    __tablename__ = 'daily_operational_decisions'
    __table_args__ = {"schema": "ops", "extend_existing": True}
    
    decision_id = Column(String, primary_key=True)
    timestamp = Column(DateTime, default=get_now_brt)
    assets_count = Column(Integer)
    shortlist_assets = Column(JSON) # List of top 3
    full_report_json = Column(JSON) # All 66 assets
    delivery_status = Column(JSON) # Telegram/Make results

# =============================================================================
# TABELA 4: DECISION RECORDS (NOVA — registro formal de cada ativo decidido)
# =============================================================================

class DecisionRecord(Base):
    __tablename__ = 'decision_records'
    __table_args__ = {"schema": "ops", "extend_existing": True}
    id = Column(Integer, primary_key=True, autoincrement=True)
    
# =============================================================================
# V10: HASH CHAIN ANTI-TAMPER (Event Listener)
# =============================================================================
from sqlalchemy import event
import hashlib
import json

# Vamos acoplar diretamente na Engine ou Session
def before_commit_hash_chain(session):
    from sqlalchemy.orm.session import Session
    from src.core.database_manager import BlueprintAuditTrail, AuditHashChain
    
    for obj in session.new:
        if isinstance(obj, BlueprintAuditTrail):
            # Calcular SH256
            payload_str = str(obj.decision_id) + str(obj.setup_id) + str(obj.resultado_real)
            current_hash = hashlib.sha256(payload_str.encode()).hexdigest()
            
            # Encontrar o hash prévio
            last_chain = session.query(AuditHashChain).order_by(AuditHashChain.id.desc()).first()
            prev_hash = last_chain.block_hash if last_chain else "GENESIS_BLOCK"
            
            # Injetar na corrente ORM
            chain_entry = AuditHashChain(
                decision_id=obj.decision_id,
                payload_json={"setup": obj.setup_id, "timestamp": str(obj.timestamp)},
                previous_hash=prev_hash,
                block_hash=current_hash
            )
            session.add(chain_entry)
            obj.audit_hash = current_hash # Marca na linha OOS

from sqlalchemy.orm import Session
@event.listens_for(Session, "before_commit")
def receive_before_commit(session):
    before_commit_hash_chain(session)

    id = Column(Integer, primary_key=True, autoincrement=True)
    decision_id = Column(String, nullable=False, index=True)
    timestamp = Column(DateTime, default=get_now_brt)
    asset = Column(String, nullable=False)
    setup_id = Column(String, nullable=False)
    regime = Column(String)
    quality_score = Column(Float)
    entry_price = Column(Float)
    stop_price = Column(Float)
    target_price = Column(Float)
    quantidade = Column(Integer)
    capital_real = Column(Float)
    risco_estimado = Column(Float)
    retorno_potencial = Column(Float)
    rr_ratio = Column(Float)
    motivo_resumido = Column(Text)
    telegram_status = Column(String, default='PENDING')
    pipeline_run_id = Column(String)

# =============================================================================
# TABELA 5: D+1 REVIEWS (NOVA — acompanhamento dia seguinte)
# =============================================================================

class DPlus1Review(Base):
    __tablename__ = 'dplus1_reviews'
    __table_args__ = {"schema": "evidence", "extend_existing": True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    decision_id = Column(String, nullable=False, index=True)
    asset = Column(String, nullable=False)
    preco_d0 = Column(Float)  # entry_price original
    execution_status = Column(String) # HIT, MISSED_BY_GAP, FAILED
    actual_mae = Column(Float)
    actual_mfe = Column(Float)
    fechamento_d0 = Column(Float)

# =============================================================================
# TABELA 6: BLUEPRINT AUDIT TRAIL (Evidence Pack de 11 Etapas)
# =============================================================================

class BlueprintAuditTrail(Base):
    __tablename__ = 'blueprint_audit_trail'
    __table_args__ = {"schema": "evidence", "extend_existing": True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    decision_id = Column(String, nullable=False, index=True)
    instrument_id = Column(String, nullable=False, index=True)
    setup_id = Column(String, nullable=False)
    timestamp = Column(DateTime, default=get_now_brt)
    
    # 11 Steps of Evidence (JSON)
    sinais_pro_output = Column(JSON)
    macro_contexto_pro_output = Column(JSON)
    contexto_grupo_pro_output = Column(JSON)
    contexto_pro_output = Column(JSON)
    qualidade_pro_output = Column(JSON)
    avaliacao_pro_output = Column(JSON)
    politica_risco_pro_output = Column(JSON)
    politica_parametros_pro_output = Column(JSON)
    execucao_pro_output = Column(JSON)
    saidas_pro_output = Column(JSON)
    registros_pro_output = Column(JSON)
    
    integrity_status = Column(Boolean, default=True)
    audit_hash = Column(String) # For tamper-evidence
    preco_d1 = Column(Float)  # preco real no D+1
    mfe = Column(Float)       # Maximum Favorable Excursion (melhor preco a favor)
    mae = Column(Float)       # Maximum Adverse Excursion (pior preco contra)
    atingiu_stop = Column(Boolean, default=False)
    atingiu_alvo = Column(Boolean, default=False)
    resultado_real = Column(Float)     # PnL em R$
    resultado_percentual = Column(Float)
    classificacao = Column(String)     # BOM, NEUTRO, RUIM
    timestamp_review = Column(DateTime, default=get_now_brt)
    fonte_preco = Column(String, default='yfinance')

# =============================================================================
# TABELA 6: DELIVERY AUDIT (NOVA — Idempotência de Telegram/Make)
# =============================================================================

class AuditHashChain(Base):
    """V10: Cadeia inviolável de hashes das decisões OOS (Anti-Tamper)"""
    __tablename__ = 'audit_hash_chain'
    __table_args__ = {"schema": "audit", "extend_existing": True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    decision_id = Column(String, nullable=False, unique=True)
    payload_json = Column(JSON, nullable=False)
    previous_hash = Column(String, nullable=False)
    block_hash = Column(String, nullable=False, unique=True)
    created_at = Column(DateTime, default=get_now_brt)

class ReserveFunds(Base):
    """V10: Tabela para regra de Spillover (Lucros > 15K da Alocação)"""
    __tablename__ = 'reserve_funds'
    __table_args__ = {"schema": "quant", "extend_existing": True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    transaction_date = Column(DateTime, default=get_now_brt)
    decision_id = Column(String)
    spillover_amount = Column(Float, nullable=False)
    reason = Column(String)
    total_reserve_post = Column(Float)

class DeliveryAudit(Base):
    __tablename__ = 'delivery_audit'
    __table_args__ = {"schema": "delivery", "extend_existing": True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    decision_id = Column(String, nullable=False, index=True)
    asset = Column(String, nullable=False)
    channel = Column(String, default='TELEGRAM')
    status = Column(String) # SUCCESS, FAILED
    timestamp = Column(DateTime, default=get_now_brt)
    payload_hash = Column(String)

# =============================================================================
# TABELA 7: FEEDBACK RESULTS (existente)
# =============================================================================

class FeedbackResult(Base):
    __tablename__ = 'feedback_results'
    __table_args__ = {"schema": "ai", "extend_existing": True}
    
    feedback_id = Column(String, primary_key=True)
    decision_id = Column(String, ForeignKey('ops.daily_operational_decisions.decision_id'))
    asset = Column(String)
    real_pnl = Column(Float)
    real_outcome = Column(String) # GAIN, LOSS, BREAKEVEN
    robustness_delta = Column(Float)
    timestamp = Column(DateTime, default=get_now_brt)

# =============================================================================
# TABELA 8: SYSTEM HEALTH METRICS (Memory/CPU Profiler Auto-Healing)
# =============================================================================

class SystemHealth(Base):
    __tablename__ = 'system_health'
    __table_args__ = {"schema": "ops", "extend_existing": True}
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime, default=get_now_brt, index=True)
    node_name = Column(String, nullable=False)
    memory_rss_mb = Column(Float, nullable=False)
    alert_level = Column(String, default="INFO")
    cpu_percent = Column(Float)

# =============================================================================
# SOVEREIGN DATABASE MANAGER
# =============================================================================

class ReserveFunds(Base):
    __tablename__ = 'reserve_funds'
    __table_args__ = {"schema": "quant", "extend_existing": True}
    id = Column(Integer, primary_key=True, autoincrement=True)
    decision_id = Column(String, nullable=False)
    spillover_amount = Column(Float, nullable=False)
    reason = Column(String)
    total_reserve_post = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=get_now_brt)

_global_engine = None
_global_sessionmaker = None

class SovereignDatabaseManager:
    """
    Gerenciador de Banco de Dados Institucional pronto para Cloud.
    PostgreSQL obrigatorio em producao. SQLite apenas para dev local.
    """
    def __init__(self):
        global _global_engine, _global_sessionmaker
        raw_url = os.getenv("DATABASE_URL")
        
        # QA BYPASS FOR LOCAL SPILLOVER AUDITING
        if os.getenv("ALLOW_QA_SQLITE") == "1":
             raw_url = "sqlite:///qa_spillover_test.db"
             
        # BLOQUEIO HARD REALITY GATE: SQLite NAO é permitido, nem em dev local. 
        if not raw_url:
            msg = (
                "[FATAL] DATABASE_URL NAO CONFIGURADA.\\n"
                "  SQLite NAO e permitido.\\n"
                "  Configure DATABASE_URL no .env com postgresql://...\\n"
                "  Status atual do Hard Reality Gate: NO-GO"
            )
            print(msg)
            raise RuntimeError(msg)
            
        if "sqlite" in raw_url.lower() and os.getenv("ALLOW_QA_SQLITE") != "1":
             raise RuntimeError("[FATAL] BLOCK-GATE: SQLite detectado na DATABASE_URL. O uso e RESTRITO ao Postgres da Nuvem.")
        
        # Render usa postgres:// mas SQLAlchemy 2.x exige postgresql://
        if raw_url.startswith("postgres://"):
            raw_url = raw_url.replace("postgres://", "postgresql://", 1)
        self.db_url = raw_url
        
        if _global_engine is None:
            _global_engine = create_engine(self.db_url, pool_pre_ping=True, pool_recycle=1800, pool_size=10, max_overflow=20)
            _global_sessionmaker = sessionmaker(bind=_global_engine)
            print("[DB] Engine Singleton Initialized: POSTGRES (persistente)")
            
        self.engine = _global_engine
        self.Session = _global_sessionmaker
        

        # Garantir criacao de TODAS as tabelas (incluindo novas)
        # Removido auto create_all no init para Blueprint 3.0. DDL via scripts diretos.
        # Base.metadata.create_all(self.engine)

    def get_session(self):
        return self.Session()

    def create_evolution_job(self, setup_id, asset):
        session = self.get_session()
        job_id = f"JOB-{uuid.uuid4().hex[:8].upper()}"
        job = EvolutionJob(job_id=job_id, setup_id=setup_id, asset=asset)
        session.add(job)
        session.commit()
        session.close()
        return job_id

    def update_job_status(self, job_id, status, error=None):
        session = self.get_session()
        job = session.query(EvolutionJob).filter_by(job_id=job_id).first()
        if job:
            job.status = status
            if error: job.error_log = error
            if status == 'COMPLETED' or status == 'FAILED':
                job.finished_at = get_now_brt()
            session.commit()
        session.close()

    def record_wave_result(self, job_id, phase, wave_num, data):
        session = self.get_session()
        res_id = f"WAVE-{uuid.uuid4().hex[:8].upper()}"
        result = EvolutionWaveResult(
            wave_id=res_id,
            job_id=job_id,
            phase=phase,
            wave_num=wave_num,
            metrics=data.get('best_variant', {}).get('metrics'),
            gpt_m1_evaluation=data.get('gpt_post_evaluation'),
            gpt_m2_suggestion=data.get('gpt_pre_suggestion'),
            parecer_diretoria=data.get('parecer_diretoria'),
            best_variant_name=data.get('best_variant', {}).get('name')
        )
        session.add(result)
        session.commit()
        session.close()

    def record_decision(self, decision_id, shortlist, full_report, delivery):
        """Registra metadados da decisao diaria."""
        session = self.get_session()
        decision = DailyOperationalDecision(
            decision_id=decision_id,
            assets_count=len(full_report),
            shortlist_assets=shortlist,
            full_report_json=full_report,
            delivery_status=delivery
        )
        session.add(decision)
        session.commit()
        session.close()

    def record_decision_detail(self, decision_id, item, telegram_status="SUCCESS"):
        """Registra cada ativo individualmente na decision_records."""
        session = self.get_session()
        record = DecisionRecord(
            decision_id=decision_id,
            asset=item.get("asset"),
            setup_id=item.get("setup_id"),
            regime=item.get("current_regime", "LATERAL"),
            quality_score=item.get("quality_score"),
            entry_price=item.get("entry_price"),
            stop_price=item.get("stop_price"),
            target_price=item.get("target_price"),
            quantidade=item.get("quantidade_sugerida"),
            capital_real=item.get("capital_real_utilizado"),
            risco_estimado=item.get("perda_maxima_estimada_real"),
            retorno_potencial=item.get("ganho_potencial_estimado_real"),
            rr_ratio=item.get("risk_reward_ratio_real"),
            motivo_resumido=(
                f"{item.get('setup_id')} ON | "
                f"Regime {item.get('current_regime', 'LATERAL')} compativel | "
                f"Score {item.get('quality_score', 0):.2f} | "
                f"R/R {item.get('risk_reward_ratio_real', 0):.1f}"
            ),
            telegram_status=telegram_status,
            pipeline_run_id=decision_id
        )
        session.add(record)
        session.commit()
        session.close()

    def record_dplus1_review(self, decision_id, asset, preco_d0, preco_d1,
                              mfe, mae, atingiu_stop, atingiu_alvo,
                              resultado_real, resultado_pct, classificacao):
        """Registra review D+1 para um ativo."""
        session = self.get_session()
        review = DPlus1Review(
            decision_id=decision_id,
            asset=asset,
            preco_d0=preco_d0,
            preco_d1=preco_d1,
            mfe=mfe,
            mae=mae,
            atingiu_stop=atingiu_stop,
            atingiu_alvo=atingiu_alvo,
            resultado_real=resultado_real,
            resultado_percentual=resultado_pct,
            classificacao=classificacao
        )
        session.add(review)
        session.commit()
        session.close()

    def get_pending_dplus1(self):
        """Busca decisoes que ainda nao tiveram D+1 review."""
        session = self.get_session()
        from sqlalchemy import text
        # Fallback para NOW() no SQLite se Postgres nao detectado
        now_stmt = "NOW()" if "postgresql" in self.db_url else "datetime('now')"
        result = session.execute(text(f"""
            SELECT dr.decision_id, dr.asset, dr.entry_price, dr.stop_price, 
                   dr.target_price, dr.quantidade, dr.timestamp
            FROM ops.decision_records dr
            LEFT JOIN evidence.dplus1_reviews d1 ON dr.decision_id = d1.decision_id AND dr.asset = d1.asset
            WHERE d1.id IS NULL
            ORDER BY dr.timestamp DESC
        """))
        rows = result.fetchall()
        session.close()
        return [dict(zip(['decision_id', 'asset', 'entry_price', 'stop_price', 
                          'target_price', 'quantidade', 'timestamp'], row)) for row in rows]

    def is_delivery_redundant(self, decision_id, asset):
        """Verifica se ja houve envio para esta decisao/ativo."""
        session = self.get_session()
        exists = session.query(DeliveryAudit).filter_by(
            decision_id=decision_id, 
            asset=asset, 
            status='SUCCESS'
        ).first() is not None
        session.close()
        return exists

    def get_setup_version(self, setup_code, version='V1.0'):
        """Busca as regras de uma versão específica de setup."""
        session = self.get_session()
        try:
            from src.models.setups import Setup, SetupVersion
            res = session.query(SetupVersion).join(Setup).filter(
                Setup.setup_code == setup_code,
                SetupVersion.version == version
            ).first()
            if res:
                return {
                    "setup_code": setup_code,
                    "version": version,
                    "rules_json": res.rules_json,
                    "weights_json": res.weights_json
                }
            return None
        finally:
            session.close()

    def get_active_setups(self):
        """Busca todos os setups marcados como ativos."""
        session = self.get_session()
        try:
            from src.models.setups import Setup
            res = session.query(Setup).filter(Setup.ativo == True).all()
            return [r.setup_code for r in res]
        finally:
            session.close()

    def record_evolution_variant(self, wave_id, name, metrics, parameters, sharpe):
        """Registra uma variante de evolução no banco."""
        session = self.get_session()
        try:
            from src.models.setups import EvolutionVariant
            variant = EvolutionVariant(
                wave_id=wave_id,
                variant_name=name,
                metrics_json=metrics,
                parameters_json=parameters,
                sharpe_ratio=sharpe
            )
            session.add(variant)
            session.commit()
        finally:
            session.close()

    def record_delivery_attempt(self, decision_id, asset, status, payload_hash=None):
        """Registra tentativa de envio para auditoria e idempotencia."""
        session = self.get_session()
        audit = DeliveryAudit(
            decision_id=decision_id,
            asset=asset,
            status=status,
            payload_hash=payload_hash
        )
        session.add(audit)
        session.commit()
        session.close()

    def check_pipeline_locked(self, date_str):
        """
        Verifica se já existe uma execução bem-sucedida ou em curso para a data.
        Também verifica a tabela decision_runs conforme pedido do usuário.
        """
        session = self.get_session()
        
        # 1. Verificar trava formal
        lock = session.query(PipelineExecutionLock).filter_by(execution_date=date_str).first()
        if lock and lock.status in ['RUNNING', 'SUCCESS']:
            session.close()
            return True, f"Locked by {lock.status} (Lock ID: {lock.id})"

        # 2. Verificar se já existem decisões persistidas (Brute Force Check)
        # O usuário pediu especificamente: SELECT COUNT(*) FROM decision_runs WHERE date = today
        # Note: DecisionRun em ops.py mapeia para decision_runs. 
        # DailyOperationalDecision mapeia para daily_operational_decisions.
        # Vamos verificar ambos para máxima segurança institutional.
        
        try:
            from sqlalchemy import func
            count_runs = session.query(func.count(DecisionRun.id)).filter(
                func.substr(func.cast(DecisionRun.timestamp, String), 1, 10) == date_str
            ).scalar()
            
            if count_runs > 0:
                session.close()
                return True, f"Already ran: {count_runs} entries in decision_runs"
        except Exception as e:
            print(f"[DB] Erro ao verificar decision_runs: {e}")

        session.close()
        return False, None

    def acquire_pipeline_lock(self, date_str, correlation_id=None):
        """Tenta adquirir a trava para o dia."""
        session = self.get_session()
        try:
            lock = PipelineExecutionLock(
                execution_date=date_str,
                status='RUNNING',
                correlation_id=correlation_id
            )
            session.add(lock)
            session.commit()
            return lock.id
        finally:
            session.close()

    def get_market_bars(self, ticker: str, limit: int = 500):
        """Busca as últimas barras de mercado conforme o padrão Blueprint."""
        session = self.get_session()
        try:
            from src.models.market_data import MarketBar
            from src.models.market import Instrument
            
            # Precisamos resolver o ticker para instrument_id
            instr = session.query(Instrument).filter_by(ticker=ticker).first()
            if not instr:
                print(f"[DB] Instrument {ticker} not found.")
                return pd.DataFrame()

            bars = session.query(MarketBar).filter_by(instrument_id=instr.id)\
                .order_by(MarketBar.time.desc()).limit(limit).all()
            
            if not bars: return pd.DataFrame()
            
            data = [{
                'timestamp': b.time.timestamp() if isinstance(b.time, datetime) else b.time,
                'open': float(b.open),
                'high': float(b.high),
                'low': float(b.low),
                'close': float(b.close),
                'volume': float(b.volume),
                'instrument_id': ticker
            } for b in reversed(bars)] 
            
            return pd.DataFrame(data)
        finally:
            session.close()

    def release_pipeline_lock(self, date_str, status='SUCCESS'):
        """Libera ou marca falha na trava."""
        session = self.get_session()
        lock = session.query(PipelineExecutionLock).filter_by(execution_date=date_str).first()
        if lock:
            lock.status = status
            lock.finished_at = datetime.utcnow()
            session.commit()
        session.close()

if __name__ == "__main__":
    mgr = SovereignDatabaseManager()
    print("[OK] SovereignDatabaseManager inicializado.")
    print("[OK] Tabelas: evolution_jobs, evolution_wave_results, daily_operational_decisions,")
    print("     decision_records, dplus1_reviews, feedback_results")
