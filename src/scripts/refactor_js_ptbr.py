import os

js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "static", "js", "cockpit_v2.js"))

with open(js_path, "r", encoding="utf-8") as f:
    js_content = f.read()

# Translations and string replacements
replacements = {
    # Pilar 1
    "Global Command Center": "Centro de Comando Operacional",
    "Asset Management Fund": "Gestão de Ativos & Portfólio",
    "Setup Governance & Overfit Check": "Governança de Setups (Auditoria)",
    "D+1 Reality Assurance": "Validação de Realidade (D+1)",
    "Evolution Factory & AI PHD": "Fábrica de Evolução (HPC)",
    
    # Table headers and specific metrics
    "causalidade": "Motivo / Causalidade",
    "Expected (Backtest)": "Previsto (Backtest)",
    "Real (Production)": "Realizado (Produção)",
    "Sizing": "Tamanho (Capital)",
    "Result": "Resultado",
    
    # Chart defaults handling empty arrays for Day 0
    "data.scatter.map": "(data.scatter || []).map",
    "data.curves.map": "(data.curves || []).map",
    "data.map": "(data || []).map",
    "const tbody = document.getElementById('catalog-body');": "const tbody = document.getElementById('catalog-body');\n    if(!data || data.length === 0) { tbody.innerHTML = '<tr><td colspan=\"5\" class=\"text-center p-4 text-gray-500\">Nenhum setup promovido encontrado</td></tr>'; return; }",
    "data.forEach(j =>": "if(!data || data.length===0) { document.getElementById('active-jobs-list').innerHTML = '<div class=\"text-gray-500 text-sm italic\">Aguardando Amostragem Real (D+1)... Sem Jobs na Fila.</div>'; return; } data.forEach(j =>",
    "const cont = document.getElementById('mutation-tracker-table');": "const cont = document.getElementById('mutation-tracker-table');\n    if(!data || data.length === 0) { cont.innerHTML = '<div class=\"text-gray-500 text-sm italic\">Nenhuma mutação observada hoje.</div>'; return; }",
}

for k, v in replacements.items():
    js_content = js_content.replace(k, v)

# Update chart rendering to handle empty arrays
# E.g., if data.bins is empty in Slippage
js_content = js_content.replace(
    "xaxis: { categories: data.bins",
    "xaxis: { categories: data.bins && data.bins.length > 0 ? data.bins : ['Aguardando Amostragem']"
)
js_content = js_content.replace(
    "series: [{ name: 'Trades', data: data.counts }]",
    "series: [{ name: 'Trades', data: data.counts && data.counts.length > 0 ? data.counts : [0] }]"
)

with open(js_path, "w", encoding="utf-8") as f:
    f.write(js_content)

print("Cockpit V2 JS Refactored (Pt-BR & Day 0).")
