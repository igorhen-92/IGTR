import os

html_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "templates", "cockpit_v2.html"))
js_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "dashboard", "static", "js", "cockpit_v2.js"))

# 1. Update HTML
with open(html_path, "r", encoding="utf-8") as f:
    html = f.read()

# Fix the Blueprint Link in Drill-Down
old_dd_header = """<h2 class="text-xl text-blue-400 font-bold mb-1" id="dd-title">Setup Drill-Down</h2>
                <p class="text-sm text-gray-400 mb-6 border-b border-gray-700 pb-2">Auditoria de Profundidade Genética (120 Métricas)</p>"""

new_dd_header = """<div class="flex justify-between items-center mb-1">
                    <h2 class="text-xl text-blue-400 font-bold" id="dd-title">Setup Drill-Down</h2>
                    <a id="dd-doc-link" href="#" target="_blank" class="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 border border-gray-600 px-3 py-1.5 rounded transition-colors inline-flex items-center">
                        📄 Acessar Blueprint do Setup
                    </a>
                </div>
                <p class="text-sm text-gray-400 mb-6 border-b border-gray-700 pb-2">Auditoria de Profundidade Genética (120 Métricas)</p>"""

if "Acessar Blueprint" not in html:
    html = html.replace(old_dd_header, new_dd_header)

# Re-structure Product Hub (Pilar 6)
old_pilar6 = """<div class="glass-panel p-6 max-w-2xl mx-auto">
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
            </div>"""

new_pilar6 = """<div class="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <!-- Tabela de Produtos Existentes -->
                <div class="glass-panel p-6">
                    <h3 class="text-lg text-emerald-400 font-bold mb-4 border-b border-gray-700 pb-2">Produtos em Carteira</h3>
                    <div class="overflow-x-auto">
                        <table class="w-full text-left border-collapse">
                            <thead>
                                <tr class="text-xs uppercase text-gray-500 border-b border-gray-800 bg-gray-900/50">
                                    <th class="px-4 py-3">Produto</th>
                                    <th class="px-4 py-3">Capital</th>
                                    <th class="px-4 py-3 text-right">Ações</th>
                                </tr>
                            </thead>
                            <tbody>
                                <tr class="border-b border-gray-800 hover:bg-gray-800/50">
                                    <td class="px-4 py-3 font-medium text-blue-300">Swing Trade B3 15K</td>
                                    <td class="px-4 py-3 text-gray-400 font-mono">R$ 15.000,00</td>
                                    <td class="px-4 py-3 text-right">
                                        <button class="text-xs text-blue-400 hover:text-blue-300 mr-2">Editar</button>
                                        <button class="text-xs text-rose-400 hover:text-rose-300">Excluir</button>
                                    </td>
                                </tr>
                            </tbody>
                        </table>
                    </div>
                    
                    <h3 class="text-lg text-emerald-400 font-bold mt-8 mb-4 border-b border-gray-700 pb-2">Cadastrar Novo Produto</h3>
                    <form class="space-y-4" onsubmit="event.preventDefault(); alert('Produto Salvo com Sucesso.');">
                        <div>
                            <label class="block text-sm text-gray-400 mb-1">Nome do Produto</label>
                            <input type="text" placeholder="Ex: Mini Índice HFT" class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">
                        </div>
                        <div class="grid grid-cols-2 gap-4">
                            <div>
                                <label class="block text-sm text-gray-400 mb-1">Capital Inicial (R$)</label>
                                <input type="number" placeholder="25000" class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">
                            </div>
                            <div>
                                <label class="block text-sm text-gray-400 mb-1">Mercado</label>
                                <select class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200"><option>B3</option><option>Cripto</option></select>
                            </div>
                        </div>
                        <div class="pt-4">
                            <button type="submit" class="w-full bg-gray-700 hover:bg-gray-600 text-white font-bold py-2 rounded transition-colors">
                                Salvar Produto
                            </button>
                        </div>
                    </form>
                </div>

                <!-- Painel de Solicitação de Evolução (HPC) -->
                <div class="glass-panel p-6 border border-emerald-900/50 relative overflow-hidden">
                    <div class="absolute top-0 right-0 p-4 opacity-10">
                        <svg class="w-32 h-32 text-emerald-500" fill="currentColor" viewBox="0 0 24 24"><path d="M12 2L2 7l10 5 10-5-10-5zM2 17l10 5 10-5M2 12l10 5 10-5"/></svg>
                    </div>
                    <h3 class="text-lg text-blue-400 font-bold mb-4 border-b border-gray-700 pb-2 relative z-10">Solicitar Nova Evolução (Motor HPC)</h3>
                    <p class="text-xs text-gray-400 mb-6 relative z-10">Conecta-se ao Orquestrador Unificado para cruzar genética via IA PHD e gerar novos Setups aderentes ao Blueprint.</p>
                    
                    <form class="space-y-4 relative z-10" onsubmit="event.preventDefault(); alert('Solicitação de Evolução Registrada no Blueprint Unificado. IA PHD notificada na fila.');">
                        <div>
                            <label class="block text-sm text-gray-400 mb-1">Produto Alvo (Destino)</label>
                            <select class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200 focus:border-blue-500">
                                <option>Swing Trade B3 15K (Core)</option>
                            </select>
                        </div>
                        <div>
                            <label class="block text-sm text-gray-400 mb-1">Espécie Genética Preferida (IA Bias)</label>
                            <select class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">
                                <option>Reversão à Média (Mean Reversion)</option>
                                <option>Seguidor de Tendência (Trend Following)</option>
                                <option>Market Maker (Scalping)</option>
                            </select>
                        </div>
                        <div>
                            <label class="block text-sm text-gray-400 mb-1">Gerações Máximas</label>
                            <input type="number" value="100" class="w-full bg-gray-900 border border-gray-700 rounded px-3 py-2 text-gray-200">
                        </div>
                        <div class="pt-6">
                            <button type="submit" class="w-full bg-blue-600 hover:bg-blue-500 text-white font-bold py-3 rounded transition-colors shadow-lg shadow-blue-900/20">
                                INICIAR PROCESSO DE EVOLUÇÃO
                            </button>
                        </div>
                    </form>
                </div>
            </div>"""

if "Produtos em Carteira" not in html:
    html = html.replace(old_pilar6, new_pilar6)

with open(html_path, "w", encoding="utf-8") as f:
    f.write(html)


# 2. Update JS
with open(js_path, "r", encoding="utf-8") as f:
    js = f.read()

# Fix the Undefined Title
old_titles = """const titles = {
                'pilar1': 'Centro de Comando Operacional',
                'pilar2': 'Gestão de Ativos & Portfólio',
                'pilar3': 'Governança de Setups (Auditoria)',
                'pilar4': 'Validação de Realidade (D+1)',
                'pilar5': 'Fábrica de Evolução (HPC) & AI PHD'
            };"""

new_titles = """const titles = {
                'pilar1': 'Centro de Comando Operacional',
                'pilar2': 'Gestão de Ativos & Portfólio',
                'pilar3': 'Governança de Setups (Auditoria)',
                'pilar4': 'Validação de Realidade (D+1)',
                'pilar5': 'Fábrica de Evolução (HPC) & AI PHD',
                'pilar6': 'Hub de Produtos & Evolução HPC'
            };"""
js = js.replace(old_titles, new_titles)

# Update Drill-Down to inject the blueprint link
if "document.getElementById('dd-doc-link')" not in js:
    js = js.replace(
        "document.getElementById('dd-title').innerText = setupId;",
        "document.getElementById('dd-title').innerText = setupId;\n    document.getElementById('dd-doc-link').href = '/api/v4/setup/' + setupId + '/doc';"
    )

with open(js_path, "w", encoding="utf-8") as f:
    f.write(js)

print("Final UX enhancements applied successfully.")
