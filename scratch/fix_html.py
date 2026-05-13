import os

file_path = r"C:\Projetos\IGTR\src\dashboard\templates\sovereign_cockpit.html"

with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

# We know lines 493-505 are broken. Let's find the `function loadPromotedDynamic(setup) {` and replace until `async function loadMatrix() {`
start_str = "function loadPromotedDynamic(setup) {"
end_str = "async function loadMatrix() {"

start_idx = content.find(start_str)
end_idx = content.find(end_str)

new_fn = """function loadPromotedDynamic(setup) {
            const container = document.getElementById('promoted-grid');
            if(container) {
                if (setup.status === "PROMOTION_QUARANTINED") {
                    container.innerHTML = `
                        <div class="bg-slate-900 border border-red-900/50 rounded-lg p-6">
                            <div class="flex justify-between items-start mb-4">
                                <div>
                                    <h4 class="text-xl font-bold text-red-400">${setup.version_id}</h4>
                                    <p class="text-sm text-slate-400 mt-1">${setup.family} | Regime: ${setup.regime}</p>
                                </div>
                                <span class="px-3 py-1 bg-red-900/50 text-red-400 text-xs rounded border border-red-800 font-bold">${setup.status}</span>
                            </div>
                            <div class="p-4 bg-red-900/20 border border-red-800 rounded">
                                <h5 class="text-red-400 font-bold">NÃO AUDITÁVEL</h5>
                                <p class="text-sm text-red-300 mt-1">Motivo: ${setup.blocking_reason || 'MISSING_TRADE_LINEAGE'}</p>
                            </div>
                        </div>
                    `;
                } else {
                    container.innerHTML = `
                        <div class="bg-slate-900 border border-emerald-900/50 rounded-lg p-6">
                            <div class="flex justify-between items-start mb-4">
                                <div>
                                    <h4 class="text-xl font-bold text-emerald-400">${setup.version_id}</h4>
                                    <p class="text-sm text-slate-400 mt-1">${setup.family} | Regime: ${setup.regime}</p>
                                    <p class="text-sm text-slate-400">max_holding_bars=${setup.max_holding_bars} | overnight_allowed=${setup.overnight_allowed}</p>
                                </div>
                                <span class="px-3 py-1 bg-emerald-900/50 text-emerald-400 text-xs rounded border border-emerald-800 font-bold">${setup.status}</span>
                            </div>
                            
                            <div class="grid grid-cols-4 gap-4 mb-4 text-sm">
                                <div class="p-3 bg-slate-800 rounded border border-slate-700">
                                    <span class="text-xs text-slate-500">Win Rate</span><br>
                                    <span class="text-emerald-400 font-bold text-lg">${setup.metrics.win_rate}</span>
                                </div>
                                <div class="p-3 bg-slate-800 rounded border border-slate-700">
                                    <span class="text-xs text-slate-500">Sharpe Líquido</span><br>
                                    <span class="text-emerald-400 font-bold text-lg">${setup.metrics.net_sharpe}</span>
                                </div>
                                <div class="p-3 bg-slate-800 rounded border border-slate-700">
                                    <span class="text-xs text-slate-500">Sortino Líquido</span><br>
                                    <span class="text-emerald-400 font-bold text-lg">${setup.metrics.net_sortino}</span>
                                </div>
                                <div class="p-3 bg-slate-800 rounded border border-yellow-800">
                                    <span class="text-xs text-slate-500">P&L Anual Líq.</span><br>
                                    <span class="text-yellow-500 font-bold text-lg">R$ ${setup.metrics.annual_net_pnl}</span>
                                </div>
                            </div>
                        </div>
                    `;
                }
            }
        }

        """

new_content = content[:start_idx] + new_fn + content[end_idx:]

with open(file_path, "w", encoding="utf-8") as f:
    f.write(new_content)

print("HTML fixed")
