import os

html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "templates", "cockpit_v2.html"))

with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

translations = {
    # Menu
    "Setup Governance": "Governança de Setups",
    "D+1 Reality Assurance": "Validação de Realidade (D+1)",
    "Evolution Factory": "Fábrica de Evolução (HPC)",
    "Dashboard V1 (Legacy)": "Dashboard V1 (Legado)",
    
    # Headers Pillar 3
    "Catálogo Mestre de Setups": "Catálogo Mestre de Setups",
    "Underwater Drawdown Chart": "Gráfico de Drawdown Submerso",
    "MFE/MAE Scatter Plot": "Dispersão de MFE/MAE",
    "Monte Carlo Spaghetti Chart (100 Curves)": "Teste de Estresse de Monte Carlo",
    
    # Headers Pillar 4
    "Edge Previsto vs Realizado": "Edge Previsto vs Realizado",
    "Slippage Distribution Histogram": "Histograma de Slippage",
    "Context Drift Tracker": "Rastreador de Desvio de Contexto",
    "False Positives Analysis (Treemap)": "Análise de Falsos Positivos (Treemap)",
    
    # Headers Pillar 5
    "Real-Time Job Tracker": "Monitor de Processos em Tempo Real",
    "Mutation Tracker (HFT)": "Rastreador de Mutações (Genética)",
    "AI PHD Historical Dossier": "Dossiê Histórico da IA PHD",
    
    # Remove MOCK endpoints from JS in HTML if any
    "/MOCK/": "/"
}

for eng, pt in translations.items():
    html = html.replace(eng, pt)

# Remove any remaining MOCK/ in JS calls
html = html.replace("MOCK/", "")

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

print("HTML translated.")
