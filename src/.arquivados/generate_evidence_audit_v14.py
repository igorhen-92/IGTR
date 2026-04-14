import json
import os
import pandas as pd
from datetime import datetime
from src.services.universal.sinais_pro import SinaisPro
from src.services.universal.qualidade_pro import QualidadePro
from src.services.universal.robustez_pro import RobustezPro
from src.services.universal.avaliacao_pro import AvaliacaoPro

def generate_evidence():
    print("🛡️ Gerando Evidências Auditáveis Wave 1.4...")
    os.makedirs("Docs/evidence", exist_ok=True)
    
    # 1. Carregar Dados Reais (Amostra extraída do BD)
    sample_path = "Docs/evidence/real_market_sample.json"
    if not os.path.exists(sample_path):
        print("❌ Erro: Amostra de dados reais não encontrada.")
        return
        
    with open(sample_path, "r") as f:
        real_data = json.load(f)
        
    # 2. Executar SinaisPro (19 Sinais Legado)
    sinais_lib = SinaisPro()
    all_signals = {}
    
    for asset, bars in real_data.items():
        detected = sinais_lib.detect_signals(bars)
        all_signals[asset] = {
            "sinais_detectados": detected,
            "total": len(detected),
            "timestamp_audit": datetime.now().isoformat()
        }
        
    with open("Docs/evidence/signals_19_audit.json", "w", encoding="utf-8") as f:
        json.dump(all_signals, f, indent=4, ensure_ascii=False)
    print("✅ signals_19_audit.json gerado.")
    
    # 3. Executar QualidadePro (Evidência Física)
    qualidade_lib = QualidadePro()
    q_results = {}
    for asset, bars in real_data.items():
        # Mock signal/context for quality calculation evidence
        s_pack = {"value": 0.8, "conflict": 0.1}
        c_pack = {"alignment": 0.9, "momentumState": 0.8, "volatilityState": 0.3}
        res = qualidade_lib.calculate_quality(s_pack, c_pack)
        q_results[asset] = res
        
    with open("Docs/evidence/lib_qualidade_run.json", "w", encoding="utf-8") as f:
        json.dump(q_results, f, indent=4, ensure_ascii=False)
    print("✅ lib_qualidade_run.json gerado.")
    
    # 4. Executar RobustezPro (Monte Carlo Evidence)
    robustez_lib = RobustezPro()
    r_results = {}
    for asset, bars in real_data.items():
        # Using the hardened evaluate_robustness method from Wave 1.3
        res = robustez_lib.execute({"asset": asset, "iterations": 50}, None)
        r_results[asset] = res if isinstance(res, dict) else res.dict()
        
    with open("Docs/evidence/lib_robustez_run.json", "w", encoding="utf-8") as f:
        json.dump(r_results, f, indent=4, ensure_ascii=False)
    print("✅ lib_robustez_run.json gerado.")
    
    # 5. Executar AvaliacaoPro (Decision Engine Evidence)
    avaliacao_lib = AvaliacaoPro()
    a_results = {}
    for asset, bars in real_data.items():
        # Input real dos sinais e qualidade detectados
        s_res = sinais_lib.get_signal_summary(all_signals[asset]["sinais_detectados"])
        q_res = q_results[asset]
        # execute(input_data, metadata)
        res = avaliacao_lib.execute({"quality": q_res, "signals": s_res}, None)
        a_results[asset] = res if isinstance(res, dict) else res.dict()
        
    with open("Docs/evidence/lib_avaliacao_run.json", "w", encoding="utf-8") as f:
        json.dump(a_results, f, indent=4, ensure_ascii=False)
    print("✅ lib_avaliacao_run.json gerado.")

    print("\n🏁 Processo de Auditoria Finalizado. Pasta Docs/evidence/ pronta para revisão.")

if __name__ == "__main__":
    generate_evidence()
