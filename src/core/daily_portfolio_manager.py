import json
import os
import sys
import logging
from datetime import datetime

# Definir Caminhos (Refletindo a arquitetura do IGTR V14)
HML_DATA_DIR = os.path.join("src", "dashboard", "data", "hml")
PORTFOLIO_FILE = os.path.join(HML_DATA_DIR, "active_portfolio.json")
SETUPS_FILE = os.path.join(HML_DATA_DIR, "setups_prod.json")
DAILY_ORDERS_FILE = os.path.join(HML_DATA_DIR, "daily_orders.json")

MAX_CAPITAL_BRL = 15000.00

logging.basicConfig(level=logging.INFO, format="%(asctime)s - SWING_MGR - %(levelname)s - %(message)s")
logger = logging.getLogger("SwingPortfolio")

def load_watched_setups():
    if not os.path.exists(PORTFOLIO_FILE):
        return []
    with open(PORTFOLIO_FILE, "r") as f:
        try:
            return json.load(f)
        except:
            return []

def load_all_setups():
    if not os.path.exists(SETUPS_FILE):
        return []
    with open(SETUPS_FILE, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except:
            return []

def generate_daily_portfolio():
    logger.info("=========================================")
    logger.info("🎯 INICIANDO GERAÇÃO DA CARTEIRA D-0 SWING")
    logger.info("=========================================")
    
    watched_ids = load_watched_setups()
    if not watched_ids:
        logger.warning("Nenhum setup favoritado no Front (Watchlist vazia). Abortando.")
        return []

    all_setups = load_all_setups()
    watched_setups = [s for s in all_setups if s.get("id") in watched_ids]
    
    logger.info(f"Setups Monitorados Ativos: {len(watched_setups)}")
    
    portfolio_allocation = []
    total_allocated = 0.0
    
    # Ordenar por Score Multimétrica (Prioridade de Alocação)
    watched_setups.sort(key=lambda x: x.get("multi_metric_score", 0), reverse=True)
    
    for s in watched_setups:
        # Puxamos a lógica de alocação que já foi gerada no engine.py e risk_manager.py
        sz = s.get("sizing_analysis", {})
        capital_needed = sz.get("capital_allocated_brl", 0.0)
        
        if total_allocated + capital_needed <= MAX_CAPITAL_BRL:
            # Emite ordem viva (Mockada para efeito de teste D-0, futuramente ligada ao engine Real)
            total_allocated += capital_needed
            order = {
                "setup_id": s.get("id"),
                "asset": s.get("asset"),
                "timeframe": s.get("timeframe"),
                "signal_type": "BUY", # Placeholder
                "status": "APPROVED",
                "allocation_brl": capital_needed,
                "shares": sz.get("lot_size", 0),
                "timestamp": datetime.now().isoformat(),
                "execution_plan": s.get("execution_analysis", {})
            }
            portfolio_allocation.append(order)
            logger.info(f"✅ Alocado: {order['setup_id']} - {order['asset']} -> {order['shares']} shares ({capital_needed:.2f} BRL)")
        else:
            logger.warning(f"❌ Rejeitado por Margem: {s.get('id')}. Custo: {capital_needed:.2f} BRL. Margem Restante: {(MAX_CAPITAL_BRL - total_allocated):.2f} BRL")
            
    logger.info("-----------------------------------------")
    logger.info(f"💰 Teto Base: R$ {MAX_CAPITAL_BRL:.2f}")
    logger.info(f"💵 Total Alocado: R$ {total_allocated:.2f}")
    logger.info(f"🛡️ Respiro Final: R$ {(MAX_CAPITAL_BRL - total_allocated):.2f}")
    
    # Salvar Carteira Diária Emitida
    with open(DAILY_ORDERS_FILE, "w", encoding="utf-8") as f:
        json.dump(portfolio_allocation, f, indent=4)
        
    return portfolio_allocation

if __name__ == "__main__":
    generate_daily_portfolio()
