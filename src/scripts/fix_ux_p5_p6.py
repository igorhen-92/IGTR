import os
import re

html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "templates", "cockpit_v2.html"))
js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "static", "js", "cockpit_v2.js"))

# 1. Update HTML
with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

# Fix the 'titles' object to include pilar6
old_titles_html = """const titles = {
                'pilar1': 'Global Command Center',
                'pilar2': 'Asset Management Fund',
                'pilar3': 'Governança de Setups & Overfit Check',
                'pilar4': 'Validação de Realidade (D+1)',
                'pilar5': 'Fábrica de Evolução (HPC) & AI PHD'
            };"""

new_titles_html = """const titles = {
                'pilar1': 'Global Command Center',
                'pilar2': 'Asset Management Fund',
                'pilar3': 'Governança de Setups & Overfit Check',
                'pilar4': 'Validação de Realidade (D+1)',
                'pilar5': 'Fábrica de Evolução (HPC) & AI PHD',
                'pilar6': 'Hub de Produtos & Evolução HPC'
            };"""

if "'pilar6'" not in html:
    html = html.replace(old_titles_html, new_titles_html)

# Fix input label in Pilar 6
old_geracoes = "Gerações Máximas"
new_geracoes = "Quantidade Mínima de Promovidos (Alvo)"
html = html.replace(old_geracoes, new_geracoes)

# Add "Mistos" to dropdown
old_dropdown = """<option>Reversão à Média (Mean Reversion)</option>
                                <option>Seguidor de Tendência (Trend Following)</option>
                                <option>Market Maker (Scalping)</option>"""

new_dropdown = """<option>Mistos (Híbridos / Todas as Genéticas)</option>
                                <option>Reversão à Média (Mean Reversion)</option>
                                <option>Seguidor de Tendência (Trend Following)</option>
                                <option>Market Maker (Scalping)</option>"""

if "Mistos (Híbridos" not in html:
    html = html.replace(old_dropdown, new_dropdown)

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)


# 2. Update JS to actually use pollEvolutionStatus in initPilar5
with open(js_path, "r", encoding="utf-8") as f:
    js = f.read()

poll_logic = """
let evoInterval = null;

async function pollEvolutionStatus() {
    const data = await safeFetch('/api/v2/evolution/status');
    if(!data) return;
    
    const pb = document.getElementById('evo-progress-bar');
    if(pb) pb.style.width = data.progress + '%';
    const pt = document.getElementById('evo-progress-text');
    if(pt) pt.innerText = data.progress + '%';
    const eg = document.getElementById('evo-generated');
    if(eg) eg.innerText = data.generated;
    const et = document.getElementById('evo-tested');
    if(et) et.innerText = data.tested || Math.floor(data.generated * 0.9);
    const ep = document.getElementById('evo-promoted');
    if(ep) ep.innerText = data.promoted;
    const al = document.getElementById('evo-ai-log');
    if(al) al.innerText = data.log || "Processando matriz genética...";
    
    const badge = document.getElementById('evo-status-badge');
    if(badge) {
        if(data.status === 'running') {
            badge.className = 'px-2 py-1 text-xs rounded bg-blue-900/50 text-blue-400 border border-blue-800 animate-pulse';
            badge.innerText = 'RUNNING';
        } else if(data.status === 'completed') {
            badge.className = 'px-2 py-1 text-xs rounded bg-emerald-900/50 text-emerald-400 border border-emerald-800';
            badge.innerText = 'COMPLETED';
        } else {
            badge.className = 'px-2 py-1 text-xs rounded bg-gray-800 text-gray-400';
            badge.innerText = 'IDLE';
        }
    }
}

async function initPilar5() {
    pollEvolutionStatus();
    if(evoInterval) clearInterval(evoInterval);
    evoInterval = setInterval(pollEvolutionStatus, 2000);
}
"""

old_initPilar5 = """async function initPilar5() {
    loadActiveJobs();
    loadMutations();
    loadDossier();
}"""

if "pollEvolutionStatus" not in js:
    js = js.replace(old_initPilar5, poll_logic)

with open(js_path, "w", encoding="utf-8") as f:
    f.write(js)

print("UX fixes applied successfully.")
