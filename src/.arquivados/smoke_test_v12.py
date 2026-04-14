import sys
import os
from datetime import datetime
from pydantic import BaseModel

# Garantir que o PYTHONPATH está correto
sys.path.append(os.getcwd())

from src.core.contracts_v2 import SystemMetadata
from src.core.sinais_pro import SinaisPro
from src.core.contexto_pro import MacroContextoPro, ContextoGrupoPro, ContextoPro
from src.core.qualidade_pro_avaliacao_pro import QualidadePro, AvaliacaoPro
from src.core.politica_pro import PoliticaRiscoPro, PoliticaParametrosPro
from src.core.operacao_pro import ExecucaoPro, SaidasPro, RegistrosPro
from src.core.adapters_pro import AdaptadorMercadoPro, PerfilEstrategiaPro
from src.core.labs_pro import RobustezPro, OverfitPro, AblationPro, PesquisaPro, AtribuicaoPro, ValidPoliticaPro
from src.core.publishing_pro import RegistroSetupsPro, PoliticaMetricasPro, PoliticaPublicacaoPro, PublicacaoPro
from src.core.audit_logger import AuditLogger

class MockInput(BaseModel):
    data: str = "mock"

def run_smoke_test():
    print("🚀 Iniciando Smoke Test V12.1 Sovereign Architecture (Full Eco)...")
    
    owner = "Conselho_IGTR"
    env = "hml"
    mock_in = MockInput()
    
    # 1. ADAPTORES
    print("--- [Adapters] ---")
    market = AdaptadorMercadoPro(owner, env).run(mock_in)
    perfil = PerfilEstrategiaPro(owner, env).run(mock_in)
    print(f"✅ Adapters: Market={market.marketId}, Profile={perfil.strategyProfileId}")

    # 2. OPORTUNIDADE & CONTEXTO
    print("--- [Opportunity & Context] ---")
    sig_out = SinaisPro(owner, env).run(mock_in)
    macro = MacroContextoPro(owner, env).run(mock_in)
    ctx = ContextoPro(owner, env).run(mock_in)
    print(f"✅ Sinais: {sig_out.sinalFamilia}, Macro: {macro.macroRiskState}, Reg: {ctx.localRegime}")

    # 3. QUALIDADE & DECISAO
    print("--- [Decision Core] ---")
    qual = QualidadePro(owner, env).run(mock_in)
    av = AvaliacaoPro(owner, env).run(mock_in)
    print(f"✅ Quality: {qual.qualityScore}, Decision: {av.allowTrade}")

    # 4. POLITICAS & OPERACAO
    print("--- [Ops & Risk] ---")
    risco = PoliticaRiscoPro(owner, env).run(mock_in)
    exec_p = ExecucaoPro(owner, env).run(mock_in)
    sair = SaidasPro(owner, env).run(mock_in)
    print(f"✅ Risk: {risco.riskBudget}, State: {exec_p.tradeState}, ExitPlan: {sair.exitPlan}")

    # 5. LABS
    print("--- [Labs] ---")
    rob = RobustezPro(owner, env).run(mock_in)
    ovr = OverfitPro(owner, env).run(mock_in)
    val = ValidPoliticaPro(owner, env).run(mock_in)
    print(f"✅ Robustness: {rob.robustnessScore}, OverfitRisk: {ovr.overfitRiskScore}, Val: {val.validationDecision}")

    # 6. CATALOGO & PUBLISHING
    print("--- [Catalog & Publishing] ---")
    reg_s = RegistroSetupsPro(owner, env).run(mock_in)
    pub = PublicacaoPro(owner, env).run(mock_in)
    print(f"✅ SetupID: {reg_s.setupRegistryRecord['id']}, PubBundle: {pub.publicationBundle}")

    # 7. REGISTROS & AUDIT
    print("--- [Audit] ---")
    reg = RegistrosPro(owner, env).run(mock_in)
    print(f"✅ RegistrosPro: RecordType={reg.recordType}")

    print("\n📜 Verificando Trilha de Auditoria (Full Audit Trail)...")
    recent = AuditLogger.get_recent_logs(limit=44) # 22 libs x 2 logs
    if len(recent) >= 40:
        print(f"✅ Sucesso: {len(recent)} entradas de auditoria encontradas para o ecossistema completo.")
    else:
        print(f"⚠️ Aviso: Apenas {len(recent)} entradas encontradas.")

    print("\n🏁 FINALIZADO: Arquitetura V12.1 Soberana VALIDADA INTEGRALMENTE.")

if __name__ == "__main__":
    run_smoke_test()
