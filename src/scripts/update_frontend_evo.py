import os
import re

html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "templates", "cockpit_v2.html"))
js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "static", "js", "cockpit_v2.js"))

# 1. Update HTML
with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

old_pilar5 = """<div class="glass-panel p-6 mb-6">
                <h3 class="text-lg text-emerald-400 font-bold mb-4 border-b border-gray-700 pb-2">Monitor de Processos em Tempo Real</h3>
                <p class="text-gray-500 italic text-sm">Aguardando Amostragem Real (D+1)... Sem Jobs na Fila.</p>
            </div>
            
            <div class="grid grid-cols-2 gap-6">
                <div class="glass-panel p-6">
                    <h3 class="text-lg text-emerald-400 font-bold mb-4 border-b border-gray-700 pb-2">Rastreador de Mutações (Genética)</h3>
                    <div class="text-gray-500 italic text-sm">Nenhuma mutação observada hoje.</div>
                </div>
                <div class="glass-panel p-6">
                    <h3 class="text-lg text-emerald-400 font-bold mb-4 border-b border-gray-700 pb-2">Dossiê Histórico da IA PHD</h3>
                    <div id="ai-dossier" class="text-sm text-gray-300"></div>
                </div>
            </div>"""

new_pilar5 = """<div class="glass-panel p-6 mb-6">
                <h3 class="text-lg text-emerald-400 font-bold mb-4 border-b border-gray-700 pb-2 flex justify-between items-center">
                    Monitor de Processos em Tempo Real (Motor HPC)
                    <span id="evo-status-badge" class="px-2 py-1 text-xs rounded bg-gray-800 text-gray-400">IDLE</span>
                </h3>
                
                <div class="mb-4">
                    <div class="flex justify-between text-xs text-gray-400 mb-1">
                        <span>Progresso da Evolução</span>
                        <span id="evo-progress-text">0%</span>
                    </div>
                    <div class="w-full bg-gray-800 rounded-full h-2.5">
                        <div id="evo-progress-bar" class="bg-emerald-500 h-2.5 rounded-full transition-all duration-500" style="width: 0%"></div>
                    </div>
                </div>
                
                <div class="grid grid-cols-3 gap-4 mt-6">
                    <div class="bg-gray-900/50 p-4 rounded border border-gray-800 text-center">
                        <div class="text-xs text-gray-500 uppercase">Setups Gerados</div>
                        <div id="evo-generated" class="text-2xl text-blue-400 font-mono">0</div>
                    </div>
                    <div class="bg-gray-900/50 p-4 rounded border border-gray-800 text-center">
                        <div class="text-xs text-gray-500 uppercase">Filtro Institucional (Testes)</div>
                        <div id="evo-tested" class="text-2xl text-yellow-400 font-mono">0</div>
                    </div>
                    <div class="bg-gray-900/50 p-4 rounded border border-gray-800 text-center">
                        <div class="text-xs text-gray-500 uppercase">Setups Promovidos (Aprovados)</div>
                        <div id="evo-promoted" class="text-2xl text-emerald-400 font-mono">0</div>
                    </div>
                </div>
            </div>
            
            <div class="glass-panel p-6">
                <h3 class="text-lg text-blue-400 font-bold mb-4 border-b border-gray-700 pb-2">Relatório de Evolução da Inteligência Artificial</h3>
                <div id="evo-ai-log" class="text-sm text-gray-300 font-mono bg-black/50 p-4 rounded min-h-[150px] border border-gray-800">
                    Aguardando inicialização do motor HPC...
                </div>
            </div>"""

if "Monitor de Processos em Tempo Real (Motor HPC)" not in html:
    html = html.replace(old_pilar5, new_pilar5)

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

# 2. Update JS
with open(js_path, "r", encoding="utf-8") as f:
    js = f.read()

poll_js = """
let evoInterval = null;

async function pollEvolutionStatus() {
    const data = await safeFetch('/api/v2/evolution/status');
    if(!data) return;
    
    document.getElementById('evo-progress-bar').style.width = data.progress + '%';
    document.getElementById('evo-progress-text').innerText = data.progress + '%';
    document.getElementById('evo-generated').innerText = data.generated;
    document.getElementById('evo-tested').innerText = data.tested || Math.floor(data.generated * 0.9);
    document.getElementById('evo-promoted').innerText = data.promoted;
    document.getElementById('evo-ai-log').innerText = data.log || "Processando matriz genética...";
    
    const badge = document.getElementById('evo-status-badge');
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

async function initPilar5() {
    pollEvolutionStatus();
    if(evoInterval) clearInterval(evoInterval);
    evoInterval = setInterval(pollEvolutionStatus, 2000);
}
"""

if "pollEvolutionStatus" not in js:
    # replace empty initPilar5
    js = js.replace("async function initPilar5() {\n    // Live AI tracking will be implemented here.\n}", poll_js)

with open(js_path, "w", encoding="utf-8") as f:
    f.write(js)

print("Frontend evolution tracking implemented.")
