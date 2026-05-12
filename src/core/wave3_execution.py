import logging
import hashlib
from datetime import datetime, timezone
from typing import Dict, Any, Optional

from src.core.wave3_risk import InstitutionalRiskEngine
from src.core.wave3_broker import BrokerFactory

logger = logging.getLogger(__name__)

class ExecutionGovernanceLayer:
    """
    Orquestrador Soberano de Execução.
    Fluxo: Signal → Dedup → Risk Check → Order → Broker → Fill → Evidence.
    """

    @staticmethod
    def generate_signal_hash(ticker: str, direction: str, signal_type: str, signal_ts: str) -> str:
        """Gera hash único para idempotência de sinais."""
        raw = f"{ticker}|{direction}|{signal_type}|{signal_ts}"
        return hashlib.sha256(raw.encode()).hexdigest()

    @staticmethod
    def process_signal(
        session,
        source: str,
        ticker: str,
        direction: str,
        signal_type: str,
        signal_timestamp: datetime,
        intended_price: float,
        quantity: float,
        trade_risk_pct: float = 0.01,
        daily_loss_pct: float = 0.02,
        cluster_exposure_pct: float = 0.10,
        broker_adapter: str = "PAPER",
        raw_payload: Optional[dict] = None
    ) -> Dict[str, Any]:
        """
        Pipeline completo de execução institucional.
        Retorna o resultado forense da cadeia inteira.
        """
        from src.models.wave3 import ExecutionSignal, ExecutionOrder, ExecutionFill, RiskCheckLog
        
        evidence = {
            "signal_id": None,
            "order_id": None,
            "fill_id": None,
            "risk_verdict": None,
            "final_status": None
        }
        
        # === STEP 0: OPERATIONAL FREEZE CHECK ===
        if InstitutionalRiskEngine.is_frozen(session, "GLOBAL"):
            evidence["final_status"] = "FROZEN"
            logger.warning("[FREEZE] Signal rejected: operational freeze active")
            return evidence
        
        # === STEP 1: Registrar Sinal ===
        sig_hash = ExecutionGovernanceLayer.generate_signal_hash(
            ticker, direction, signal_type, signal_timestamp.isoformat()
        )
        
        # Idempotência: checka se já existe
        existing = session.query(ExecutionSignal).filter_by(signal_hash=sig_hash).first()
        if existing:
            evidence["final_status"] = "DUPLICATE"
            evidence["signal_id"] = existing.signal_id
            logger.warning(f"[DEDUP] Signal duplicado detectado: {sig_hash[:16]}...")
            return evidence
        
        signal = ExecutionSignal(
            source=source,
            instrument_ticker=ticker,
            direction=direction,
            signal_type=signal_type,
            raw_payload=raw_payload,
            signal_hash=sig_hash,
            signal_timestamp=signal_timestamp,
            status="RECEIVED"
        )
        session.add(signal)
        session.flush()
        evidence["signal_id"] = signal.signal_id
        
        # === STEP 2: Risk Check (with DB session for persistent freeze) ===
        risk_result = InstitutionalRiskEngine.check_risk(
            signal_timestamp=signal_timestamp,
            trade_risk_pct=trade_risk_pct,
            daily_loss_pct=daily_loss_pct,
            cluster_exposure_pct=cluster_exposure_pct,
            session=session
        )
        
        risk_log = RiskCheckLog(
            signal_id=signal.signal_id,
            verdict=risk_result["verdict"],
            rejection_reason=risk_result["rejection_reason"],
            kill_switch_ok=risk_result["kill_switch_ok"],
            stale_signal_ok=risk_result["stale_signal_ok"],
            max_loss_trade_ok=risk_result["max_loss_trade_ok"],
            max_loss_day_ok=risk_result["max_loss_day_ok"],
            correlated_exposure_ok=risk_result["correlated_exposure_ok"]
        )
        session.add(risk_log)
        evidence["risk_verdict"] = risk_result["verdict"]
        
        if risk_result["verdict"] != "APPROVED":
            signal.status = f"RISK_{risk_result['verdict']}"
            evidence["final_status"] = f"RISK_{risk_result['verdict']}"
            logger.warning(f"[RISK] Ordem bloqueada: {risk_result['rejection_reason']}")
            return evidence
        
        signal.status = "RISK_APPROVED"
        
        # === STEP 3: Criar Ordem ===
        order = ExecutionOrder(
            signal_id=signal.signal_id,
            instrument_ticker=ticker,
            direction=direction,
            order_type="MARKET",
            quantity=quantity,
            intended_price=intended_price,
            broker_adapter=broker_adapter,
            status="PENDING"
        )
        session.add(order)
        session.flush()
        evidence["order_id"] = order.order_id
        
        # === STEP 4: Enviar ao Broker ===
        try:
            adapter = BrokerFactory.get_adapter(broker_adapter)
            broker_result = adapter.submit_order({
                "ticker": ticker,
                "direction": direction,
                "quantity": quantity,
                "intended_price": intended_price
            })
        except Exception as e:
            order.status = "REJECTED"
            evidence["final_status"] = "BROKER_ERROR"
            logger.error(f"[BROKER] Erro ao submeter ordem: {e}")
            return evidence
        
        order.broker_order_id = broker_result.get("broker_fill_id")
        order.status = broker_result.get("status", "UNKNOWN")
        order.submitted_at = datetime.now(timezone.utc)
        
        # === STEP 5: Registrar Fill ===
        if broker_result["status"] == "FILLED":
            fill = ExecutionFill(
                order_id=order.order_id,
                fill_price=broker_result["fill_price"],
                fill_quantity=broker_result["fill_quantity"],
                slippage_bps=broker_result.get("slippage_bps", 0),
                latency_ms=broker_result.get("latency_ms", 0),
                broker_fill_id=broker_result.get("broker_fill_id"),
                broker_timestamp=broker_result.get("broker_timestamp")
            )
            session.add(fill)
            session.flush()
            evidence["fill_id"] = fill.fill_id
            signal.status = "EXECUTED"
            evidence["final_status"] = "EXECUTED"
        else:
            signal.status = broker_result["status"]
            evidence["final_status"] = broker_result["status"]
        
        return evidence
