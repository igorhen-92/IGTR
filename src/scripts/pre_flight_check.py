import h5py
import os
import sys

# Alinhamento com o Orchestrator
ASSETS = ["ABEV3", "B3SA3", "BBAS3", "BBDC3", "BBDC4", "BBSE3", "BPAC11", "BRAP4", "BRFS3", "BRKM5", "CCRO3", "CEAB3", "CMIG4", "CPFE3", "CPLE6", "CSAN3", "CSNA3", "CYRE3", "EGIE3", "ELET3", "ELET6", "EMBR3", "ENGI11", "EQTL3", "EZTC3", "FLRY3", "GGBR4", "GOAU4", "HAPV3", "HYPE3", "IGTI11", "IRBR3", "JBSS3", "KLBN11", "LREN3", "MGLU3", "PETR4", "RENT3", "VALE3", "WEGE3", "YDUQ3"]
HDF5_PATH = "src/dashboard/data/hml/market_ticks_base_2Y.hdf5"

def run_check():
    print(f"🔍 [PRE-FLIGHT] Auditando integridade do HDF5 para {len(ASSETS)} ativos...")
    
    if not os.path.exists(HDF5_PATH):
        print(f"❌ FATAL: Arquivo HDF5 não encontrado em {HDF5_PATH}")
        sys.exit(1)
        
    try:
        with h5py.File(HDF5_PATH, 'r') as f:
            available = list(f.keys())
            missing = [a for a in ASSETS if a not in available]
            
            if missing:
                print(f"⚠️ AVISO: {len(missing)} ativos ausentes no HDF5: {missing}")
                # Não abortamos, mas avisamos a diretoria
            else:
                print(f"✅ SUCESSO: Todos os {len(ASSETS)} ativos estão presentes no HDF5.")
                
            print(f"📊 Total de datasets disponíveis: {len(available)}")
    except Exception as e:
        print(f"❌ ERRO ao ler HDF5: {e}")
        sys.exit(1)

if __name__ == "__main__":
    run_check()
