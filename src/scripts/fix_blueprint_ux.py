import os
import re

html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "templates", "cockpit_v2.html"))
js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "static", "js", "cockpit_v2.js"))
router_v2_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "routers", "cockpit_v2.py"))

# 1. Update HTML
with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

# Update Pilar 5 Tracking Panel
old_pilar5 = """<div class="grid grid-cols-3 gap-4 mt-6">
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
                </div>"""

new_pilar5 = """<div class="grid grid-cols-4 gap-4 mt-6">
                    <div class="bg-gray-900/50 p-4 rounded border border-gray-800 text-center">
                        <div class="text-[10px] text-gray-500 uppercase">Fase Atual</div>
                        <div id="evo-phase" class="text-xl text-yellow-400 font-mono">0/4</div>
                    </div>
                    <div class="bg-gray-900/50 p-4 rounded border border-gray-800 text-center">
                        <div class="text-[10px] text-gray-500 uppercase">Ativos (Universo)</div>
                        <div id="evo-assets" class="text-xl text-blue-400 font-mono">0/68</div>
                    </div>
                    <div class="bg-gray-900/50 p-4 rounded border border-gray-800 text-center">
                        <div class="text-[10px] text-gray-500 uppercase">Mutações Geradas</div>
                        <div id="evo-generated" class="text-xl text-purple-400 font-mono">0/2720</div>
                    </div>
                    <div class="bg-gray-900/50 p-4 rounded border border-gray-800 text-center">
                        <div class="text-[10px] text-emerald-600 uppercase font-bold">Eleitos (Pós-F4)</div>
                        <div id="evo-promoted" class="text-xl text-emerald-400 font-mono">0</div>
                    </div>
                </div>"""

if "Setups Promovidos (Aprovados)" in html:
    html = html.replace(old_pilar5, new_pilar5)

# Update Pilar 6 Request Form
old_input = """<div class="mb-4">
                                <label class="block text-xs text-gray-400 uppercase mb-2">Quantidade Mínima de Promovidos (Alvo)</label>
                                <input id="evo-req-min" type="number" value="5" class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">
                            </div>"""

new_input = """<div class="mb-4 bg-gray-900 border border-gray-700 rounded p-4">
                                <div class="text-xs text-blue-400 font-bold mb-1">CONTRATO BLUEPRINT V2 (HARD-CODED)</div>
                                <div class="text-xs text-gray-400 font-mono">
                                    • 68 Ativos Monitorados<br>
                                    • 4 Fases de Evolução Sucessiva<br>
                                    • 10 Variantes Genéticas por Ativo/Fase<br>
                                    • Total: 2720 Setups Estressados
                                </div>
                            </div>"""

if "evo-req-min" in html:
    html = html.replace(old_input, new_input)

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

# 2. Update JS payload
with open(js_path, "r", encoding="utf-8") as f:
    js = f.read()

# Fix the payload extraction since evo-req-min is gone
js = js.replace("min_promoted: parseInt(document.getElementById('evo-req-min').value)", "min_promoted: 0")

# Update the poll function to read phase and assets
poll_update = """    const ephase = document.getElementById('evo-phase');
    if(ephase) ephase.innerText = (data.phase || 0) + '/4';
    const eas = document.getElementById('evo-assets');
    if(eas) eas.innerText = (data.assets || 0) + '/68';
    const eg = document.getElementById('evo-generated');
    if(eg) eg.innerText = data.generated + '/2720';
    const ep = document.getElementById('evo-promoted');
    if(ep) ep.innerText = data.promoted;
    const al = document.getElementById('evo-ai-log');
    if(al) al.innerText = data.log || "Aguardando matriz genética...";"""

# Replace the inner block of pollEvolutionStatus
old_poll_inner = """    const eg = document.getElementById('evo-generated');
    if(eg) eg.innerText = data.generated;
    const et = document.getElementById('evo-tested');
    if(et) et.innerText = data.tested || Math.floor(data.generated * 0.9);
    const ep = document.getElementById('evo-promoted');
    if(ep) ep.innerText = data.promoted;
    const al = document.getElementById('evo-ai-log');
    if(al) al.innerText = data.log || "Processando matriz genética...";"""

if "evo-tested" in js:
    js = js.replace(old_poll_inner, poll_update)

with open(js_path, "w", encoding="utf-8") as f:
    f.write(js)
    
print("UX elements aligned with Blueprint rules.")
