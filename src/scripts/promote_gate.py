import json
import os
import shutil
import sys
import logging

HML_PATH = "src/dashboard/data/hml/setups_prod.json"
PROD_PATH = "src/dashboard/data/prod/setups_prod.json"

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger("Gatekeeper")

def DATA_COMPLETENESS_VALIDATOR(s):
    required_dicts = [
        "execution_analysis", "distribution_data", "regime_analysis",
        "liquidity_analysis", "signal_intelligence", "governance_audit"
    ]
    for rd in required_dicts:
        if rd not in s or not isinstance(s[rd], dict) or len(s[rd]) == 0:
            return False, f"Missing or empty dict: {rd}"
    
    dist = s.get("distribution_data", {})
    if not dist.get("pnl_histogram") or not dist.get("monthly_returns_heatmap") or not dist.get("regime_boxplot"):
        return False, "Missing deep arrays in distribution_data (pnl_histogram, heatmap, boxplot)"
        
    return True, "OK"

def execute_promote_gate():
    logger.info("=========================================")
    logger.info("🛡️ Iniciando DEMILITARIZED PROMOTE GATE")
    logger.info("=========================================")
    
    if not os.path.exists(HML_PATH):
        logger.error(f"FATAL: HML snapshot {HML_PATH} não encontrado.")
        sys.exit(1)
        
    with open(HML_PATH, "r", encoding="utf-8") as f:
        try:
            setups = json.load(f)
        except json.JSONDecodeError as e:
            logger.error(f"FATAL: JSON corrompido em HML: {e}")
            sys.exit(1)
            
    if not setups or len(setups) == 0:
        logger.error("FATAL: HML database vazia. Abortando Promote.")
        sys.exit(1)
        
    total = len(setups)
    failed = 0
    errors = []
    
    for s in setups:
        setup_id = s.get('id', 'UNKNOWN')
        passed, msg = DATA_COMPLETENESS_VALIDATOR(s)
        if not passed:
            failed += 1
            errors.append(f"[{setup_id}] {msg}")
            
    if failed > 0:
        logger.error(f"PROMOTE REJEITADO. {failed}/{total} setups falharam na malha estrita do front-end.")
        for e in errors[:10]:
            logger.error(f"  -> {e}")
        if len(errors) > 10:
            logger.error(f"  -> ... e mais {len(errors)-10} erros")
        sys.exit(1)
        
    # Copy to Production
    os.makedirs(os.path.dirname(PROD_PATH), exist_ok=True)
    shutil.copy2(HML_PATH, PROD_PATH)
    
    logger.info(f"PROMOTE AUTORIZADO! {total} setups validados e promovidos para a Produção.")
    
if __name__ == "__main__":
    execute_promote_gate()
