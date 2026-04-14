import json
import os
import uuid
from datetime import datetime
import logging

LEDGER_FILE = os.path.join("src", "dashboard", "data", "hml", "real_trades_ledger.json")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - REALITY_LAYER - %(levelname)s - %(message)s")
logger = logging.getLogger("Ledger")

def load_ledger():
    if not os.path.exists(LEDGER_FILE):
        return []
    with open(LEDGER_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except:
            return []

def save_ledger(data):
    with open(LEDGER_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)

def open_real_position(setup_id, asset, entry_price, size, reason, stop_loss, target):
    """Abre uma posição física auditável (Bloco 6 - Trade Reality Layer)"""
    ledger = load_ledger()
    
    trade_record = {
        "event_id": str(uuid.uuid4()),
        "setup_id": setup_id,
        "asset": asset,
        "status": "OPEN",
        "entry_timestamp": datetime.now().isoformat(),
        "entry_price": entry_price,
        "exit_price": None,
        "size": size,
        "stop_loss": stop_loss,
        "target": target,
        "reason_entry": reason,
        "reason_exit": None,
        "pnl_brl": 0.0,
        "pnl_R": 0.0,
        "slippage_bps": 0.0,
        "override_human": False
    }
    
    ledger.append(trade_record)
    save_ledger(ledger)
    logger.info(f"🟢 TRADE ABERTO: {asset} via {setup_id} -> {size} shares @ {entry_price}")
    return trade_record

def close_real_position(event_id, exit_price, reason, override=False):
    """Fecha a posição calculando PnL e Slippage Real"""
    ledger = load_ledger()
    target_trade = next((t for t in ledger if t["event_id"] == event_id), None)
    
    if not target_trade:
        logger.error(f"Trade {event_id} não encontrado no Ledger.")
        return False
        
    if target_trade["status"] == "CLOSED":
        logger.warning(f"Trade {event_id} já estava fechado.")
        return False
        
    target_trade["status"] = "CLOSED"
    target_trade["exit_price"] = exit_price
    target_trade["reason_exit"] = reason
    target_trade["override_human"] = override
    target_trade["exit_timestamp"] = datetime.now().isoformat()
    
    # Calculate Real PnL (Long only assumption for IGTR Swing)
    gross_pnl = (exit_price - target_trade["entry_price"]) * target_trade["size"]
    target_trade["pnl_brl"] = round(gross_pnl, 2)
    
    # Fake Slippage Inject for realism representation (To be mapped from broker real execution)
    target_trade["slippage_bps"] = 2.0 
    
    # Calculate Multiple R assuming risk was based on distance to Stop
    distance_to_stop = target_trade["entry_price"] - target_trade["stop_loss"]
    if distance_to_stop > 0:
        target_trade["pnl_R"] = round((exit_price - target_trade["entry_price"]) / distance_to_stop, 2)
        
    save_ledger(ledger)
    
    color = "🔵" if gross_pnl >= 0 else "🔴"
    logger.info(f"{color} TRADE FECHADO: {target_trade['asset']} -> PnL: R$ {gross_pnl:.2f} ({target_trade['pnl_R']} R)")
    return target_trade

if __name__ == "__main__":
    # Teste Rápido de Inserção Cega
    t1 = open_real_position("S3103", "BBDC4", entry_price=14.20, size=500, reason="Swing Portfolio D-0 Signal", stop_loss=13.80, target=15.00)
    close_real_position(t1["event_id"], exit_price=14.80, reason="Target Reached")
