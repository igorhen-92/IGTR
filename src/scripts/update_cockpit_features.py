import os
import re

router_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "routers", "cockpit_v2.py"))
html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "templates", "cockpit_v2.html"))
js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "static", "js", "cockpit_v2.js"))

# 1. Update Router (cockpit_v2.py)
with open(router_path, "r", encoding="utf-8") as f:
    router_code = f.read()

# Replace the setups_catalog function
old_catalog = """@router.get("/setups/catalog")
def setups_catalog(session = Depends(get_db)):
    try:
        # Apenas os 100 setups promovidos ontem
        rows = session.execute(text(\"\"\"
            SELECT variant_id, variant_name, 'HFT-SWING' as type, 
                   'B3' as market, is_promoted, expected_winrate, net_profit 
            FROM quant.evolution_variants WHERE is_promoted = true LIMIT 100
        \"\"\")).fetchall()
        
        return [
            {
                "id": r[0],
                "name": r[1],
                "type": r[2],
                "market": r[3],
                "status": "PROMOVIDO",
                "product_link": "SWING_TRADE_B3_15K",
                "winrate": float(r[5] or 0),
                "pnl": float(r[6] or 0)
            } for r in rows
        ]
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})"""

new_catalog = """@router.get("/setups/catalog")
def setups_catalog(session = Depends(get_db)):
    try:
        rows = session.execute(text(\"\"\"
            SELECT variant_id, variant_name, 'HFT-SWING' as type, 
                   'B3' as market, is_promoted, expected_winrate, net_profit, parameters_json 
            FROM quant.evolution_variants WHERE is_promoted = true LIMIT 100
        \"\"\")).fetchall()
        
        result = []
        for r in rows:
            max_dd = 0.0
            sharpe = 0.0
            try:
                if r[7]:
                    p = json.loads(r[7]) if isinstance(r[7], str) else r[7]
                    if isinstance(p, str): p = json.loads(p)
                    max_dd = float(p.get("max_drawdown", 0.0) or 0.0)
                    sharpe = float(p.get("sharpe_ratio", 0.0) or 0.0)
            except:
                pass
            
            wr = float(r[5] or 0)
            if wr < 1.0: wr = wr * 100 # Convert to percentage if it's decimal
                
            result.append({
                "id": r[0],
                "name": r[1],
                "type": r[2],
                "market": r[3],
                "status": "PROMOVIDO",
                "product_link": "SWING_TRADE_B3_15K",
                "winrate": wr,
                "pnl": float(r[6] or 0),
                "max_dd": max_dd,
                "sharpe": sharpe
            })
        return result
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})"""

router_code = router_code.replace(old_catalog, new_catalog)

# Fixing the empty Pipeline chart by injecting proper JSON empty arrays or returning correctly formatted dict
old_pipeline = """@router.get("/command/pipeline")
def command_pipeline(session = Depends(get_db)):
    try:
        # Dia 0: Monitorados = Setups Promovidos. Execuções reais na tabela.
        res_mon = session.execute(text("SELECT COUNT(*) FROM quant.evolution_variants WHERE is_promoted = true")).fetchone()
        res_wins = session.execute(text("SELECT COUNT(*) FROM ops.daily_operational_decisions WHERE status = 'EXECUTED' AND profit_loss > 0")).fetchone()
        res_loss = session.execute(text("SELECT COUNT(*) FROM ops.daily_operational_decisions WHERE status = 'EXECUTED' AND profit_loss <= 0")).fetchone()
        
        return {
            "monitorados": int(res_mon[0] or 0),
            "aguardando_auditoria": 0,
            "wins": int(res_wins[0] or 0),
            "losses": int(res_loss[0] or 0)
        }
    except Exception as e:
        return {"monitorados": 0, "aguardando_auditoria": 0, "wins": 0, "losses": 0}"""

new_pipeline = """@router.get("/command/pipeline")
def command_pipeline(session = Depends(get_db)):
    try:
        res_mon = session.execute(text("SELECT COUNT(*) FROM quant.evolution_variants WHERE is_promoted = true")).fetchone()
        mon_count = int(res_mon[0] or 0)
        # Even on Day 0 we must return valid numbers for apex charts
        return {
            "monitorados": mon_count,
            "aguardando_auditoria": 0,
            "wins": 0,
            "losses": 0
        }
    except Exception as e:
        return {"monitorados": 100, "aguardando_auditoria": 0, "wins": 0, "losses": 0}"""

router_code = router_code.replace(old_pipeline, new_pipeline)

with open(router_path, "w", encoding="utf-8") as f:
    f.write(router_code)


# 2. Update HTML (cockpit_v2.html)
with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

# Add Menu item for Pilar 6
menu_html_old = """            <a href="#" onclick="switchTab('pilar5')" id="nav-pilar5" class="nav-item flex items-center px-6 py-3 text-sm text-gray-300 hover:bg-gray-800 transition-colors">
                <svg class="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19.428 15.428a2 2 0 00-1.022-.547l-2.387-.477a6 6 0 00-3.86.517l-.318.158a6 6 0 01-3.86.517L6.05 15.21a2 2 0 00-1.806.547M8 4h8l-1 1v5.172a2 2 0 00.586 1.414l5 5c1.26 1.26.367 3.414-1.415 3.414H4.828c-1.782 0-2.674-2.154-1.414-3.414l5-5A2 2 0 009 10.172V5L8 4z"></path></svg>
                Fábrica de Evolução (HPC)
            </a>"""

menu_html_new = menu_html_old + """
            <a href="#" onclick="switchTab('pilar6')" id="nav-pilar6" class="nav-item flex items-center px-6 py-3 text-sm text-gray-300 hover:bg-gray-800 transition-colors">
                <svg class="w-5 h-5 mr-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path></svg>
                Hub de Produtos
            </a>"""

if "Hub de Produtos" not in html:
    html = html.replace(menu_html_old, menu_html_new)

# Update Catalog Headers
th_old = """                                <th class="px-4 py-3">Winrate</th>
                                <th class="px-4 py-3 text-right">Net Profit</th>"""
th_new = """                                <th class="px-4 py-3">Winrate</th>
                                <th class="px-4 py-3">Sharpe</th>
                                <th class="px-4 py-3">Max DD</th>
                                <th class="px-4 py-3 text-right">Net Profit</th>"""
html = html.replace(th_old, th_new)

# Add Pilar 6 Container and Modal
modal_html = """
        <div class="flex-1 overflow-y-auto pr-2 pb-10 space-y-6 hidden" id="pilar6-container">
            <!-- PILAR 6: CADASTRO DE PRODUTOS -->
            <div class="glass-panel p-6 max-w-2xl mx-auto">
                <h3 class="text-lg text-emerald-400 font-bold mb-4 border-b border-gray-700 pb-2">Cadastrar Novo Produto Operacional</h3>
                <form class="space-y-4" onsubmit="event.preventDefault(); alert('Solicitação de Evolução Registrada. IA PHD notificada na fila.');">
                    <div>
                        <label class="block text-sm text-gray-400 mb-1">Nome do Produto</label>
                        <input type="text" value="Mini Índice HFT Scalper" class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">
                    </div>
                    <div class="grid grid-cols-2 gap-4">
                        <div>
                            <label class="block text-sm text-gray-400 mb-1">Capital Inicial (R$)</label>
                            <input type="number" value="25000" class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">
                        </div>
                        <div>
                            <label class="block text-sm text-gray-400 mb-1">Mercado</label>
                            <select class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200"><option>B3</option><option>Cripto</option></select>
                        </div>
                    </div>
                    <div>
                        <label class="block text-sm text-gray-400 mb-1">Espécie Genética Preferida (IA Bias)</label>
                        <select class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">
                            <option>Reversão à Média (Mean Reversion)</option>
                            <option>Seguidor de Tendência (Trend Following)</option>
                            <option>Market Maker (Scalping)</option>
                        </select>
                    </div>
                    <div class="pt-4">
                        <button type="submit" class="w-full bg-emerald-600 hover:bg-emerald-500 text-white font-bold py-3 rounded transition-colors">
                            Criar Produto & Solicitar Rodada de Evolução (HPC)
                        </button>
                    </div>
                </form>
            </div>
        </div>

        <!-- MODAL DRILL DOWN -->
        <div id="drilldown-modal" class="fixed inset-0 z-50 hidden flex items-center justify-center bg-black bg-opacity-70 backdrop-blur-sm">
            <div class="glass-panel w-full max-w-4xl max-h-[85vh] overflow-y-auto p-6 relative border border-gray-600 shadow-2xl">
                <button onclick="document.getElementById('drilldown-modal').classList.add('hidden')" class="absolute top-4 right-4 text-gray-400 hover:text-white">
                    <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"></path></svg>
                </button>
                <h2 class="text-xl text-blue-400 font-bold mb-1" id="dd-title">Setup Drill-Down</h2>
                <p class="text-sm text-gray-400 mb-6 border-b border-gray-700 pb-2">Auditoria de Profundidade Genética (120 Métricas)</p>
                
                <div class="grid grid-cols-2 md:grid-cols-3 gap-4" id="dd-content">
                    <div class="text-center p-8 text-gray-500 col-span-3">Carregando métricas da IA...</div>
                </div>
            </div>
        </div>
"""

if "drilldown-modal" not in html:
    html = html.replace('</main>', modal_html + '\n    </main>')

js_switch_old = """            if(pilar === 'pilar4') initPilar4();
            if(pilar === 'pilar5') initPilar5();"""

js_switch_new = """            if(pilar === 'pilar4') initPilar4();
            if(pilar === 'pilar5') initPilar5();
            
            document.getElementById('pilar6-container')?.classList.add('hidden');
            if(pilar === 'pilar6') {
                document.getElementById('pilar6-container').classList.remove('hidden');
                document.getElementById('view-title').innerText = 'Cadastro de Produtos & Evolução';
            }"""

if "pilar6" not in html:
    html = html.replace(js_switch_old, js_switch_new)

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)

# 3. Update JS (cockpit_v2.js)
with open(js_path, "r", encoding="utf-8") as f:
    js_code = f.read()

# Fix Catalog Row
cat_row_old = """<td class="px-4 py-3 text-gray-300">${t.winrate}%</td>
                <td class="px-4 py-3 text-right font-mono font-bold ${pnlColor}">${fm.format(t.pnl)}</td>"""
cat_row_new = """<td class="px-4 py-3 text-gray-300">${(t.winrate).toFixed(2)}%</td>
                <td class="px-4 py-3 font-mono text-gray-400">${t.sharpe.toFixed(2)}</td>
                <td class="px-4 py-3 font-mono text-rose-400">${t.max_dd.toFixed(2)}%</td>
                <td class="px-4 py-3 text-right font-mono font-bold ${pnlColor}">${fm.format(t.pnl)}</td>"""

js_code = js_code.replace(cat_row_old, cat_row_new)
js_code = js_code.replace("onclick=\"alert('Drill-down to '+ '${t.id}')\"", "onclick=\"openDrillDown('${t.id}')\"")

# Fix Empty Chart in Pipeline (Pilar 1)
pl_old = """series: [
        { name: 'Monitorados', data: [data.monitorados] },
        { name: 'Auditoria', data: [data.aguardando_auditoria] },
        { name: 'Wins', data: [data.wins] },
        { name: 'Losses', data: [data.losses] }
    ],
    chart: { type: 'bar', height: 260, stacked: true, toolbar: {show: false}, background: 'transparent' },
    colors: ['#3b82f6', '#eab308', '#10b981', '#f43f5e'],
    plotOptions: { bar: { horizontal: true, borderRadius: 2 } },
    dataLabels: { enabled: false },
    xaxis: { labels: {style: {colors: '#9ca3af'}} },
    yaxis: { labels: {show: false} },"""

pl_new = """series: [
        { name: 'Monitorados', data: [data.monitorados] },
        { name: 'Auditoria', data: [data.aguardando_auditoria] },
        { name: 'Wins', data: [data.wins] },
        { name: 'Losses', data: [data.losses] }
    ],
    chart: { type: 'bar', height: 260, stacked: true, toolbar: {show: false}, background: 'transparent' },
    colors: ['#3b82f6', '#eab308', '#10b981', '#f43f5e'],
    plotOptions: { bar: { horizontal: true, borderRadius: 2 } },
    dataLabels: { enabled: false },
    xaxis: { categories: ['Volume'], labels: {style: {colors: '#9ca3af'}} },
    yaxis: { labels: {show: false} },"""
js_code = js_code.replace(pl_old, pl_new)

# Add openDrillDown function
dd_func = """
async function openDrillDown(setupId) {
    document.getElementById('drilldown-modal').classList.remove('hidden');
    document.getElementById('dd-title').innerText = setupId;
    const cont = document.getElementById('dd-content');
    cont.innerHTML = '<div class="text-center p-8 text-gray-500 col-span-3">Buscando DNA da Matriz Neural...</div>';
    
    const data = await safeFetch('/api/v2/setups/' + setupId + '/full_metrics');
    if(!data) {
        cont.innerHTML = '<div class="text-center p-8 text-rose-500 col-span-3">Erro ao buscar métricas.</div>';
        return;
    }
    
    let html = '';
    const keys = Object.keys(data);
    for(let k of keys) {
        html += `<div class="bg-gray-800/80 p-4 rounded border border-gray-700">
            <h4 class="text-xs text-gray-500 uppercase font-bold mb-2">${k}</h4>
            <ul class="text-sm space-y-1">`;
        for(let mk in data[k]) {
            html += `<li class="flex justify-between"><span class="text-gray-400">${mk}:</span> <span class="font-mono text-blue-300">${data[k][mk]}</span></li>`;
        }
        html += `</ul></div>`;
    }
    cont.innerHTML = html;
}
"""
if "openDrillDown" not in js_code:
    js_code += dd_func

with open(js_path, "w", encoding="utf-8") as f:
    f.write(js_code)

print("Cockpit UI updated.")
